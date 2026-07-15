from __future__ import annotations

from app.db.models import Photo


class SearchService:
    def query(self, photos: list[Photo], query: str) -> list[Photo]:
        terms = {term for term in query.lower().split() if term}
        if not terms:
            return photos

        scored: list[tuple[int, Photo]] = []
        for photo in photos:
            haystack = f"{photo.file_name} {photo.category.value} {photo.ocr_text} {photo.search_text}".lower()
            score = sum(1 for term in terms if term in haystack)
            if score:
                scored.append((score, photo))
        return [photo for _, photo in sorted(scored, key=lambda item: item[0], reverse=True)]
