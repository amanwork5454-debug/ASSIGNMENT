from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import Photo
from app.schemas import DuplicateGroup, NearDuplicatePair
from app.services.duplicate_service import DuplicateService

router = APIRouter(prefix="/duplicates", tags=["duplicates"])
service = DuplicateService()


@router.get("/exact", response_model=list[DuplicateGroup])
def exact_duplicates(db: Session = Depends(get_db)) -> list[DuplicateGroup]:
    photos = db.query(Photo).all()
    grouped = service.exact_groups(photos)
    return [DuplicateGroup(key=sha, photo_ids=ids) for sha, ids in grouped.items()]


@router.get("/near", response_model=list[NearDuplicatePair])
def near_duplicates(
    threshold: int = Query(default=8, ge=0, le=64),
    db: Session = Depends(get_db),
) -> list[NearDuplicatePair]:
    photos = db.query(Photo).all()
    pairs = service.near_pairs(photos, threshold)
    return [NearDuplicatePair(photo_id_1=a, photo_id_2=b, distance=d) for a, b, d in pairs]
