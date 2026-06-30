import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, UUIDMixin


class Assessment(UUIDMixin, Base):
    __tablename__ = "assessments"

    vendor_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("vendors.id", ondelete="CASCADE"), nullable=False
    )
    triggered_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL")
    )
    rubric_profile_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("rubric_profiles.id"), nullable=False
    )
    status: Mapped[str] = mapped_column(String(50), default="pending", nullable=False)
    weighted_score: Mapped[float | None] = mapped_column(Float)
    verdict: Mapped[str | None] = mapped_column(String(50))
    score_capped: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    # Raw LLM extraction payload, kept for auditability / re-scoring.
    llm_extraction_raw: Mapped[dict | None] = mapped_column(JSONB)
    reviewer_notes: Mapped[str | None] = mapped_column(Text)
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    vendor: Mapped["Vendor"] = relationship(back_populates="assessments")  # noqa: F821
    rubric_profile: Mapped["RubricProfile"] = relationship(back_populates="assessments")  # noqa: F821
    dimension_scores: Mapped[list["DimensionScore"]] = relationship(
        back_populates="assessment", cascade="all, delete-orphan"
    )


class DimensionScore(UUIDMixin, Base):
    __tablename__ = "dimension_scores"

    assessment_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("assessments.id", ondelete="CASCADE"), nullable=False
    )
    dimension_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("rubric_dimensions.id"), nullable=False
    )
    raw_score: Mapped[int | None] = mapped_column(Integer)  # 1-5
    weighted_contribution: Mapped[float | None] = mapped_column(Float)
    rationale: Mapped[str | None] = mapped_column(Text)
    # Proof backing this score (merged from the former assessment_evidence table).
    # List of: {"quote", "page", "document_id", "unproven", "llm_verified", "human_verified"}
    evidence: Mapped[list | None] = mapped_column(JSONB)
    score_capped: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    cap_reason: Mapped[str | None] = mapped_column(String(512))
    human_override: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    override_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL")
    )

    assessment: Mapped["Assessment"] = relationship(back_populates="dimension_scores")
    dimension: Mapped["RubricDimension"] = relationship()  # noqa: F821
