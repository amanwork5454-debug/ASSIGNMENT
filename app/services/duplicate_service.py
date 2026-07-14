from __future__ import annotations

from collections import defaultdict

from app.db.models import Photo
from app.services.hash_service import HashService


class DuplicateService:
    def __init__(self, hash_service: HashService | None = None) -> None:
        self.hash_service = hash_service or HashService()

    def exact_groups(self, photos: list[Photo]) -> dict[str, list[str]]:
        grouped: dict[str, list[str]] = defaultdict(list)
        for photo in photos:
            grouped[photo.sha256].append(photo.id)
        return {sha: ids for sha, ids in grouped.items() if len(ids) > 1}

    def near_pairs(self, photos: list[Photo], threshold: int) -> list[tuple[str, str, int]]:
        pairs: list[tuple[str, str, int]] = []
        for i, photo in enumerate(photos):
            for j in range(i + 1, len(photos)):
                other = photos[j]
                distance = self.hash_service.phash_distance(photo.phash, other.phash)
                if distance <= threshold and photo.sha256 != other.sha256:
                    pairs.append((photo.id, other.id, distance))
        return pairs
