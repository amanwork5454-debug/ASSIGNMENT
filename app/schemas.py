from pydantic import BaseModel, Field


class IngestLocalRequest(BaseModel):
    path: str = Field(..., description="Absolute path to local directory with images")


class IngestGoogleRequest(BaseModel):
    oauth_token: str = Field(..., min_length=3)
    max_items: int = Field(100, ge=1, le=1000)


class IngestResponse(BaseModel):
    status: str
    message: str


class PhotoOut(BaseModel):
    id: str
    source: str
    file_path: str
    sha256: str
    phash: str
    category: str


class DuplicateGroup(BaseModel):
    key: str
    photo_ids: list[str]


class NearDuplicatePair(BaseModel):
    photo_id_1: str
    photo_id_2: str
    distance: int


class FaceClusterOut(BaseModel):
    cluster_id: str
    photo_ids: list[str]


class SearchResponse(BaseModel):
    results: list[PhotoOut]
