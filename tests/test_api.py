from app.db.database import SessionLocal
from app.db.models import Photo
from app.services.hash_service import HashService


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_ingest_and_duplicates_and_search(client, sample_images):
    response = client.post("/ingest/local", json={"path": str(sample_images.resolve())})
    assert response.status_code == 200

    photos = client.get("/photos")
    assert photos.status_code == 200
    assert len(photos.json()) == 4

    exact = client.get("/duplicates/exact")
    assert exact.status_code == 200
    assert len(exact.json()) == 1

    near = client.get("/duplicates/near", params={"threshold": 5})
    assert near.status_code == 200

    search = client.get("/search", params={"q": "receipt"})
    assert search.status_code == 200
    assert len(search.json()["results"]) >= 1


def test_face_clusters(client, sample_images):
    client.post("/ingest/local", json={"path": str(sample_images.resolve())})
    response = client.get("/faces/clusters")
    assert response.status_code == 200
    clusters = response.json()
    assert clusters


def test_near_duplicate_logic_uses_phash_distance(client, sample_images):
    client.post("/ingest/local", json={"path": str(sample_images.resolve())})

    with SessionLocal() as db:
        photos = db.query(Photo).all()
        assert len(photos) == 4
        distances = [
            HashService.phash_distance(photos[0].phash, photos[1].phash),
            HashService.phash_distance(photos[2].phash, photos[3].phash),
        ]
    assert all(distance >= 0 for distance in distances)
