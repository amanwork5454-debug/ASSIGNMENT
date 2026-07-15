import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, Enum, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class PhotoSource(str, enum.Enum):
    LOCAL = "local"
    GOOGLE = "google"


class Category(str, enum.Enum):
    DOCUMENTS = "documents"
    PRESCRIPTIONS = "prescriptions"
    RECEIPTS = "receipts"
    PEOPLE = "people"
    TRAVEL = "travel"
    PETS = "pets"
    OTHER = "other"


class Photo(Base):
    __tablename__ = "photos"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    source: Mapped[PhotoSource] = mapped_column(Enum(PhotoSource), index=True)
    source_id: Mapped[str | None] = mapped_column(String(255), nullable=True, unique=True)
    file_path: Mapped[str] = mapped_column(String(1024), unique=True, index=True)
    file_name: Mapped[str] = mapped_column(String(255), index=True)
    mime_type: Mapped[str | None] = mapped_column(String(100), nullable=True)
    sha256: Mapped[str] = mapped_column(String(64), index=True)
    phash: Mapped[str] = mapped_column(String(32), index=True)
    ocr_text: Mapped[str] = mapped_column(Text, default="")
    category: Mapped[Category] = mapped_column(Enum(Category), default=Category.OTHER, index=True)
    search_text: Mapped[str] = mapped_column(Text, default="")
    width: Mapped[int | None] = mapped_column(Integer, nullable=True)
    height: Mapped[int | None] = mapped_column(Integer, nullable=True)
    captured_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    face_embeddings: Mapped[list["FaceEmbedding"]] = relationship(back_populates="photo", cascade="all, delete-orphan")


class FaceEmbedding(Base):
    __tablename__ = "face_embeddings"
    __table_args__ = (UniqueConstraint("photo_id", "cluster_id", name="uq_photo_cluster"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    photo_id: Mapped[str] = mapped_column(ForeignKey("photos.id", ondelete="CASCADE"), index=True)
    cluster_id: Mapped[str] = mapped_column(String(64), index=True)
    confidence: Mapped[float] = mapped_column(Float, default=0.5)

    photo: Mapped[Photo] = relationship(back_populates="face_embeddings")
