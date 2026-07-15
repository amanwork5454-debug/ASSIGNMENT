from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import text

from app.api.routes.duplicates import router as duplicates_router
from app.api.routes.faces import router as faces_router
from app.api.routes.health import router as health_router
from app.api.routes.ingest import router as ingest_router
from app.api.routes.photos import router as photos_router
from app.api.routes.search import router as search_router
from app.core.logging import configure_logging
from app.db.database import engine
from app.db.models import Base

configure_logging()


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    with engine.begin() as connection:
        try:
            connection.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        except Exception:
            # Extension creation is optional for sqlite/local fallbacks.
            pass
    yield


app = FastAPI(title="AI Photo Manager", version="0.1.0", lifespan=lifespan)


app.include_router(health_router)
app.include_router(ingest_router)
app.include_router(photos_router)
app.include_router(duplicates_router)
app.include_router(faces_router)
app.include_router(search_router)
