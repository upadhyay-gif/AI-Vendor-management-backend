import uuid
from datetime import datetime

from pydantic import BaseModel

from app.schemas.common import ORMModel


class AssessmentCreate(BaseModel):
    vendor_id: uuid.UUID
    rubric_profile_id: uuid.UUID | None = None  # defaults to the org/global default


class DimensionScoreOut(ORMModel):
    id: uuid.UUID
    dimension_id: uuid.UUID
    raw_score: int | None
    weighted_contribution: float | None
    rationale: str | None
    # Proof backing this score: list of {quote, page, document_id, unproven, ...}
    evidence: list | None
    score_capped: bool
    cap_reason: str | None
    human_override: bool


class AssessmentOut(ORMModel):
    id: uuid.UUID
    vendor_id: uuid.UUID
    rubric_profile_id: uuid.UUID
    triggered_by: uuid.UUID | None
    status: str
    weighted_score: float | None
    verdict: str | None
    score_capped: bool
    reviewer_notes: str | None
    started_at: datetime
    completed_at: datetime | None


class AssessmentDetail(AssessmentOut):
    dimension_scores: list[DimensionScoreOut] = []


class ScoreOverride(BaseModel):
    raw_score: int
    rationale: str | None = None


class ReviewDecision(BaseModel):
    reviewer_notes: str | None = None
    override_verdict: str | None = None  # optional manual verdict override
