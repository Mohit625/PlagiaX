import uuid
from datetime import datetime, timezone

from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.db import Base


def _uuid() -> str:
    return str(uuid.uuid4())


def _now() -> datetime:
    return datetime.now(timezone.utc)


class Submission(Base):
    __tablename__ = "submissions"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    filename: Mapped[str | None] = mapped_column(String, nullable=True)
    language: Mapped[str] = mapped_column(String)
    code: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)


class Comparison(Base):
    __tablename__ = "comparisons"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    submission_a_id: Mapped[str] = mapped_column(String, ForeignKey("submissions.id"))
    submission_b_id: Mapped[str] = mapped_column(String, ForeignKey("submissions.id"))
    token_similarity: Mapped[float] = mapped_column(Float)
    ast_similarity: Mapped[float] = mapped_column(Float)
    final_score: Mapped[float] = mapped_column(Float)
    risk: Mapped[str] = mapped_column(String)
    raw_report: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)


class Rewrite(Base):
    __tablename__ = "rewrites"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    submission_id: Mapped[str] = mapped_column(String, ForeignKey("submissions.id"))
    rewritten_code: Mapped[str] = mapped_column(Text)
    success: Mapped[bool] = mapped_column(Boolean)
    plagiarism_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    attempts: Mapped[list] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)


class Report(Base):
    __tablename__ = "reports"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=_uuid)
    comparison_id: Mapped[str | None] = mapped_column(String, ForeignKey("comparisons.id"), nullable=True)
    rewrite_id: Mapped[str | None] = mapped_column(String, ForeignKey("rewrites.id"), nullable=True)
    report_json: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)
