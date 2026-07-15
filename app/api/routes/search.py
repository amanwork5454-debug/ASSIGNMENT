from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import Photo
from app.schemas import PhotoOut, SearchResponse
from app.services.search_service import SearchService

router = APIRouter(prefix="/search", tags=["search"])
service = SearchService()


@router.get("", response_model=SearchResponse)
def search_photos(q: str = Query(..., min_length=1), db: Session = Depends(get_db)) -> SearchResponse:
    photos = db.query(Photo).all()
    results = service.query(photos, q)
    return SearchResponse(
        results=[
            PhotoOut(
                id=photo.id,
                source=photo.source.value,
                file_path=photo.file_path,
                sha256=photo.sha256,
                phash=photo.phash,
                category=photo.category.value,
            )
            for photo in results
        ]
    )
