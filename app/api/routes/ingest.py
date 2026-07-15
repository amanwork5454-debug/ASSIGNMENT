from fastapi import APIRouter, HTTPException

from app.schemas import IngestGoogleRequest, IngestLocalRequest, IngestResponse
from app.workers.tasks import ingest_google_task, ingest_local_task

router = APIRouter(prefix="/ingest", tags=["ingest"])


@router.post("/local", response_model=IngestResponse)
def ingest_local(payload: IngestLocalRequest) -> IngestResponse:
    try:
        result = ingest_local_task.delay(payload.path)
        count = int(result.get(timeout=30)) if hasattr(result, "get") else int(result)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return IngestResponse(status="accepted", message=f"ingested {count} local photos")


@router.post("/google", response_model=IngestResponse)
def ingest_google(payload: IngestGoogleRequest) -> IngestResponse:
    try:
        result = ingest_google_task.delay(payload.oauth_token, payload.max_items)
        count = int(result.get(timeout=30)) if hasattr(result, "get") else int(result)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return IngestResponse(status="accepted", message=f"ingested {count} google photos")
