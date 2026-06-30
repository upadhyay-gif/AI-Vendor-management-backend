import uuid

from sqlalchemy import Boolean, Float, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, CreatedAtMixin, UUIDMixin


class RubricProfile(UUIDMixin, CreatedAtMixin, Base):
    """A configurable scoring profile. Weights are editable without code changes."""

    __tablename__ = "rubric_profiles"

    org_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("organisations.id", ondelete="CASCADE")
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    # Convenience cache of {dimension_key: weight}; source of truth is RubricDimension rows.
    dimension_weights: Mapped[dict | None] = mapped_column(JSONB)
    approve_threshold: Mapped[float] = mapped_column(Float, default=4.5, nullable=False)
    conditional_threshold: Mapped[float] = mapped_column(Float, default=3.0, nullable=False)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    organisation: Mapped["Organisation | None"] = relationship(  # noqa: F821
        back_populates="rubric_profiles"
    )
    dimensions: Mapped[list["RubricDimension"]] = relationship(
        back_populates="profile",
        cascade="all, delete-orphan",
        order_by="RubricDimension.display_order",
    )
    assessments: Mapped[list["Assessment"]] = relationship(back_populates="rubric_profile")  # noqa: F821


class RubricDimension(UUIDMixin, Base):
    __tablename__ = "rubric_dimensions"

    profile_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("rubric_profiles.id", ondelete="CASCADE"), nullable=False
    )
    dimension_key: Mapped[str] = mapped_column(String(100), nullable=False)
    label: Mapped[str] = mapped_column(String(255), nullable=False)
    weight: Mapped[float] = mapped_column(Float, nullable=False)
    # raw_score at or below this value caps the overall assessment score (critical domain).
    # 0 means "never caps".
    score_cap_trigger: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    # {"1": "descriptor", ..., "5": "descriptor"}
    scoring_criteria: Mapped[dict | None] = mapped_column(JSONB)
    guidance_prompt: Mapped[str | None] = mapped_column(Text)
    display_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    profile: Mapped["RubricProfile"] = relationship(back_populates="dimensions")
