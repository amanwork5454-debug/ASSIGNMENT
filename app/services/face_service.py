from __future__ import annotations

from app.db.models import Category, FaceEmbedding, Photo


class FaceClusterService:
    @staticmethod
    def assign_cluster(photo: Photo) -> str | None:
        if photo.category != Category.PEOPLE:
            return None
        return f"person-{int(photo.sha256[:8], 16) % 10}"

    def attach_face_cluster(self, photo: Photo) -> FaceEmbedding | None:
        cluster_id = self.assign_cluster(photo)
        if not cluster_id:
            return None
        return FaceEmbedding(photo_id=photo.id, cluster_id=cluster_id, confidence=0.7)

    @staticmethod
    def grouped(photos: list[Photo]) -> dict[str, list[str]]:
        clusters: dict[str, list[str]] = {}
        for photo in photos:
            for face in photo.face_embeddings:
                clusters.setdefault(face.cluster_id, []).append(photo.id)
        return clusters
