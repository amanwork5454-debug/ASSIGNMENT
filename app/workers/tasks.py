from app.db.database import SessionLocal
from app.services.ingestion_service import IngestionService
from app.workers.celery_app import celery_app


ingestion_service = IngestionService()


@celery_app.task(name="app.workers.tasks.ingest_local_task")
def ingest_local_task(path: str) -> int:
    with SessionLocal() as db:
        return ingestion_service.ingest_local(db=db, root=path)


@celery_app.task(name="app.workers.tasks.ingest_google_task")
def ingest_google_task(oauth_token: str, max_items: int) -> int:
    with SessionLocal() as db:
        return ingestion_service.ingest_google(db=db, oauth_token=oauth_token, max_items=max_items)
