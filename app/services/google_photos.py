from __future__ import annotations


class GooglePhotosClient:
    """Pluggable adapter for Google Photos ingestion.

    This starter intentionally returns deterministic demo records when real API
    credentials and transport are unavailable in local/test environments.
    """

    def fetch_media_items(self, oauth_token: str, max_items: int) -> list[dict[str, str]]:
        if not oauth_token:
            return []
        return [
            {
                "source_id": f"google-demo-{index}",
                "file_name": f"google_photo_{index}.jpg",
                "file_path": f"/data/google/google_photo_{index}.jpg",
            }
            for index in range(1, max_items + 1)
        ]
