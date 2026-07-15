import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from PIL import Image

os.environ["DATABASE_URL"] = "sqlite:///./test_assignment.db"
os.environ["CELERY_TASK_ALWAYS_EAGER"] = "true"

from app.main import app  # noqa: E402
from app.db.database import engine  # noqa: E402
from app.db.models import Base  # noqa: E402


@pytest.fixture(autouse=True)
def reset_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


@pytest.fixture
def sample_images(tmp_path: Path) -> Path:
    src = tmp_path / "images"
    src.mkdir(parents=True, exist_ok=True)

    image_a = Image.new("RGB", (128, 128), color=(255, 255, 255))
    image_a.save(src / "receipt_sample.jpg")
    image_a.save(src / "receipt_sample_copy.jpg")

    image_b = Image.new("RGB", (128, 128), color=(250, 250, 250))
    image_b.save(src / "trip_photo.jpg")

    image_c = Image.new("RGB", (128, 128), color=(20, 20, 20))
    image_c.save(src / "family_selfie.jpg")
    return src
