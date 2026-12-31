
from __future__ import annotations

import enum
import uuid
from datetime import datetime

from sqlalchemy import (
    JSON,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

JSONType = JSON().with_variant(JSONB(), "postgresql")


def _uuid() -> str:
    return str(uuid.uuid4())


class Base(DeclarativeBase):
    pass


class DocStatus(enum.StrEnum):
    queued = "queued"
    reading = "reading"
    read = "read"
    classifying = "classifying"
    split = "split"
    ready = "ready"
    extracting = "extracting"
    extracted = "extracted"
    duplicate_file = "duplicate_file"
    failed = "failed"


class Priority(enum.StrEnum):
    urgent = "urgent"
    normal = "normal"
    bulk = "bulk"


class Batch(Base):
    __tablename__ = "batches"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=_uuid
    )
    name: Mapped[str] = mapped_column(String(200), default="")
    priority: Mapped[Priority] = mapped_column(
        Enum(Priority, name="priority"),
        default=Priority.normal,
    )
    status: Mapped[str] = mapped_column(
        String(20), default="processing"
    )
    created_by: Mapped[str] = mapped_column(String(100), default="")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    grouped_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )


class Document(Base):
    __tablename__ = "documents"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=_uuid
    )
    batch_id: Mapped[str] = mapped_column(
        ForeignKey("batches.id"), index=True
    )
    parent_id: Mapped[str | None] = mapped_column(
        ForeignKey("documents.id"), nullable=True, index=True
    )
    file_hash: Mapped[str | None] = mapped_column(
        String(64), nullable=True
    )
    filename: Mapped[str] = mapped_column(String(300))
    storage_path: Mapped[str] = mapped_column(String(500))
    source_format: Mapped[str] = mapped_column(
        String(20), default="unknown"
    )
    page_start: Mapped[int | None] = mapped_column(
        Integer, nullable=True
    )
    page_end: Mapped[int | None] = mapped_column(
        Integer, nullable=True
    )
    page_texts: Mapped[list[str] | None] = mapped_column(
        JSONType, nullable=True
    )
    doc_type: Mapped[str | None] = mapped_column(
        String(30), nullable=True, index=True
    )
    status: Mapped[DocStatus] = mapped_column(
        Enum(DocStatus, name="doc_status"),
        default=DocStatus.queued,
    )
    claimed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    duplicate_of: Mapped[str | None] = mapped_column(
        String(36), nullable=True
    )
    flags: Mapped[list[str]] = mapped_column(JSONType, default=list)
    error: Mapped[str | None] = mapped_column(Text, nullable=True)
    trace_id: Mapped[str | None] = mapped_column(
        String(32), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )

    __table_args__ = (
        Index(
            "uq_documents_file_hash",
            "file_hash",
            unique=True,
            postgresql_where=text("file_hash IS NOT NULL"),
        ),
    )
