"""SQLAlchemy models.

Tables from the build plan:
- profile_documents   id, source, title, raw_text, updated_at
- profile_chunks      id, document_id, text, embedding (vector), tsv (tsvector), metadata
- jobs                id, source, external_id, url, company, title, location, raw_jd,
                      parsed_jd, dedupe_hash (unique)
- job_runs            id, job_id, thread_id, status, fit_score, gaps, cost_usd, latency_ms
- drafts              id, run_id, kind, content, edited_content, approved_at
- applications        id, job_id, status, applied_at, follow_up_at
- eval_cases          id, jd_text, relevant_chunk_ids, fit_label

LangGraph's Postgres checkpointer creates its own tables.
"""

import uuid
from datetime import datetime
from typing import Any

from pgvector.sqlalchemy import Vector
from sqlalchemy import Computed, DateTime, ForeignKey, Index, Text, func
from sqlalchemy.dialects.postgresql import JSONB, TSVECTOR
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

EMBEDDING_DIM = 1536  # text-embedding-3-small


class Base(DeclarativeBase):
    pass


class ProfileDocument(Base):
    __tablename__ = "profile_documents"

    id: Mapped[int] = mapped_column(primary_key=True)
    source: Mapped[str] = mapped_column(unique=True)
    title: Mapped[str]
    raw_text: Mapped[str] = mapped_column(Text)
    content_hash: Mapped[str]
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class ProfileChunk(Base):
    __tablename__ = "profile_chunks"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True)
    document_id: Mapped[int] = mapped_column(
        ForeignKey("profile_documents.id", ondelete="CASCADE"), index=True
    )
    text: Mapped[str] = mapped_column(Text)
    embedding: Mapped[list[float]] = mapped_column(Vector(EMBEDDING_DIM))
    tsv: Mapped[Any] = mapped_column(
        TSVECTOR, Computed("to_tsvector('english', text)", persisted=True)
    )
    metadata_: Mapped[dict[str, Any]] = mapped_column("metadata", JSONB, default=dict)

    __table_args__ = (
        Index("ix_profile_chunks_tsv", "tsv", postgresql_using="gin"),
        Index(
            "ix_profile_chunks_embedding_hnsw",
            "embedding",
            postgresql_using="hnsw",
            postgresql_ops={"embedding": "vector_cosine_ops"},
        ),
    )


class Job(Base):
    __tablename__ = "jobs"

    id: Mapped[int] = mapped_column(primary_key=True)
    source: Mapped[str]
    external_id: Mapped[str | None]
    url: Mapped[str | None]
    company: Mapped[str]
    title: Mapped[str]
    location: Mapped[str | None]
    raw_jd: Mapped[str] = mapped_column(Text)
    parsed_jd: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    dedupe_hash: Mapped[str] = mapped_column(unique=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class JobRun(Base):
    __tablename__ = "job_runs"

    id: Mapped[int] = mapped_column(primary_key=True)
    job_id: Mapped[int] = mapped_column(ForeignKey("jobs.id"), index=True)
    thread_id: Mapped[str] = mapped_column(unique=True)
    status: Mapped[str] = mapped_column(server_default="running")
    fit_score: Mapped[int | None]
    gaps: Mapped[list[Any] | None] = mapped_column(JSONB)
    cost_usd: Mapped[float | None]
    latency_ms: Mapped[int | None]
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class Draft(Base):
    __tablename__ = "drafts"

    id: Mapped[int] = mapped_column(primary_key=True)
    run_id: Mapped[int] = mapped_column(
        ForeignKey("job_runs.id", ondelete="CASCADE"), index=True
    )
    kind: Mapped[str]
    content: Mapped[str] = mapped_column(Text)
    edited_content: Mapped[str | None] = mapped_column(Text)
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class Application(Base):
    __tablename__ = "applications"

    id: Mapped[int] = mapped_column(primary_key=True)
    job_id: Mapped[int] = mapped_column(ForeignKey("jobs.id"), unique=True)
    status: Mapped[str] = mapped_column(server_default="approved")
    applied_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    follow_up_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class EvalCase(Base):
    __tablename__ = "eval_cases"

    id: Mapped[int] = mapped_column(primary_key=True)
    jd_text: Mapped[str] = mapped_column(Text)
    relevant_chunk_ids: Mapped[list[str]] = mapped_column(JSONB)
    fit_label: Mapped[str]
