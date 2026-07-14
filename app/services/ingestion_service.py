from __future__ import annotations

import logging
from pathlib import Path

from PIL import Image, UnidentifiedImageError
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.models import Category, Photo, PhotoSource
from app.services.classification_service import CategoryService
from app.services.face_service import FaceClusterService
from app.services.google_photos import GooglePhotosClient
from app.services.hash_service import HashService

logger = logging.getLogger(__name__)

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".gif", ".webp", ".tiff"}


class IngestionService:
    def __init__(
        self,
        hash_service: HashService | None = None,
        category_service: CategoryService | None = None,
        face_cluster_service: FaceClusterService | None = None,
        google_client: GooglePhotosClient | None = None,
    ) -> None:
        self.hash_service = hash_service or HashService()
        self.category_service = category_service or CategoryService()
        self.face_cluster_service = face_cluster_service or FaceClusterService()
        self.google_client = google_client or GooglePhotosClient()
        self.settings = get_settings()

    def ingest_local(self, db: Session, root: str) -> int:
        root_path = Path(root)
        if not root_path.is_absolute() or not root_path.exists():
            raise ValueError("path must be an existing absolute directory")

        count = 0
        for file_path in root_path.rglob("*"):
            if count >= self.settings.local_ingest_max_files:
                break
            if file_path.is_dir() or file_path.suffix.lower() not in IMAGE_EXTENSIONS:
                continue
            self._upsert_photo(db, str(file_path), PhotoSource.LOCAL)
            count += 1
        db.commit()
        logger.info("ingested %s local files", count)
        return count

    def ingest_google(self, db: Session, oauth_token: str, max_items: int) -> int:
        items = self.google_client.fetch_media_items(oauth_token=oauth_token, max_items=max_items)
        count = 0
        for item in items:
            existing = db.query(Photo).filter(Photo.source_id == item["source_id"]).first()
            if existing:
                continue
            photo = Photo(
                source=PhotoSource.GOOGLE,
                source_id=item["source_id"],
                file_path=item["file_path"],
                file_name=item["file_name"],
                mime_type="image/jpeg",
                sha256="0" * 64,
                phash="0" * 16,
                category=Category.OTHER,
                search_text="google imported",
                ocr_text="",
            )
            db.add(photo)
            count += 1
        db.commit()
        logger.info("ingested %s google items", count)
        return count

    def _upsert_photo(self, db: Session, file_path: str, source: PhotoSource) -> Photo:
        existing = db.query(Photo).filter(Photo.file_path == file_path).first()
        if existing:
            return existing

        sha256 = self.hash_service.sha256_for_file(file_path)
        phash = self.hash_service.phash_for_file(file_path)
        file_name = Path(file_path).name
        category, ocr_text = self.category_service.categorize(file_name=file_name, file_path=file_path)

        width = None
        height = None
        mime_type = None
        try:
            with Image.open(file_path) as image:
                width, height = image.size
                mime_type = Image.MIME.get(image.format)
        except (FileNotFoundError, UnidentifiedImageError):
            pass

        photo = Photo(
            source=source,
            file_path=file_path,
            file_name=file_name,
            mime_type=mime_type,
            sha256=sha256,
            phash=phash,
            category=category,
            ocr_text=ocr_text,
            search_text=f"{file_name} {category.value} {ocr_text}".strip(),
            width=width,
            height=height,
        )
        db.add(photo)
        db.flush()

        face_embedding = self.face_cluster_service.attach_face_cluster(photo)
        if face_embedding:
            db.add(face_embedding)
        return photo
