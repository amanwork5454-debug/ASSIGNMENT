from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, selectinload

from app.db.database import get_db
from app.db.models import Photo
from app.schemas import FaceClusterOut
from app.services.face_service import FaceClusterService

router = APIRouter(prefix="/faces", tags=["faces"])
service = FaceClusterService()


@router.get("/clusters", response_model=list[FaceClusterOut])
def face_clusters(db: Session = Depends(get_db)) -> list[FaceClusterOut]:
    photos = db.query(Photo).options(selectinload(Photo.face_embeddings)).all()
    grouped = service.grouped(photos)
    return [FaceClusterOut(cluster_id=cluster, photo_ids=ids) for cluster, ids in grouped.items()]
