# ASSIGNMENT 2 - AI Photo Manager Backend

Production-style starter backend for Assignment 2 with:
- FastAPI API
- PostgreSQL (pgvector image)
- Redis + Celery worker
- Local + Google Photos ingestion adapter
- Exact + near-duplicate detection
- Category classification (documents/prescriptions/receipts/people/travel/pets/other)
- Face grouping with deterministic fallback
- Natural-language search fallback
- Docker deployment + automated tests

## Project Structure

```
app/
  api/routes/
  core/
  db/
  services/
  workers/
docs/architecture.md
tests/
Dockerfile
docker-compose.yml
.env.example
```

## Quick Start (Docker)

```bash
cp .env.example .env
docker compose up --build
```

API: `http://localhost:8000`

## Local Development

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Optional for local sqlite-based test/dev fallback:
# DATABASE_URL=sqlite:///./assignment.db
uvicorn app.main:app --reload
```

## Running Tests

```bash
python -m pytest -q
```

## Core Endpoints

- `GET /health`
- `POST /ingest/local` with `{ "path": "/absolute/path/to/images" }`
- `POST /ingest/google` with `{ "oauth_token": "token", "max_items": 100 }`
- `GET /photos`
- `GET /duplicates/exact`
- `GET /duplicates/near?threshold=8`
- `GET /faces/clusters`
- `GET /search?q=travel receipts`

## Notes

- Google Photos integration is implemented through a pluggable adapter with deterministic demo payloads for local/test environments.
- OCR and face grouping expose replaceable interfaces, with deterministic fallbacks to keep tests lightweight and repeatable.
- The stack is pgvector-ready through PostgreSQL image selection; embedding retrieval can be added by extending the search adapter.
