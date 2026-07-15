from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import Photo
from app.schemas import PhotoOut

router = APIRouter(prefix="/photos", tags=["photos"])


@router.get("", response_model=list[PhotoOut])
def list_photos(db: Session = Depends(get_db)) -> list[PhotoOut]:
    photos = db.query(Photo).order_by(Photo.created_at.desc()).all()
    return [
        PhotoOut(
            id=photo.id,
            source=photo.source.value,
            file_path=photo.file_path,
            sha256=photo.sha256,
            phash=photo.phash,
            category=photo.category.value,
        )
        for photo in photos
    ]
