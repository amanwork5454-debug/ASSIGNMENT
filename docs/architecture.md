# Architecture and Design Decisions

## Overview
This project implements a modular AI-powered photo management backend using **FastAPI + PostgreSQL (pgvector-ready) + Redis + Celery**.

## Components
- **FastAPI API service**: ingestion, listing, duplicate detection, face cluster retrieval, search, health.
- **Celery worker**: asynchronous processing for local and Google ingestion tasks.
- **PostgreSQL (pgvector image)**: persistent metadata storage; ready for vector extension.
- **Redis**: Celery broker/backend.

## Processing Pipeline
1. Ingest from local path or Google adapter.
2. Compute exact hash (SHA256).
3. Compute near-duplicate signal (pHash).
4. Run OCR/category rules through a pluggable adapter.
5. Run face-cluster adapter with deterministic fallback for constrained environments.
6. Build search text index and expose query endpoint.

## AI Design Choices
- **Exact duplicates**: SHA256 equality.
- **Near duplicates**: pHash + configurable Hamming threshold.
- **Classification**: OCR/rule-based baseline with interfaces designed to plug model-based classifiers.
- **Face grouping**: adapter-friendly architecture with deterministic fallback cluster IDs used in tests.
- **Natural language search**: robust text-based fallback abstraction; can be replaced by embedding + pgvector retrieval.

## Scalability Notes (100k images)
- Database indexes on sha256/phash/category/source/file path.
- Async ingestion via Celery workers.
- Configurable ingestion cap and threshold controls.
- Pluggable adapters allow progressive model upgrades without API changes.
