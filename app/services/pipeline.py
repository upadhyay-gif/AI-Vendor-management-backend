"""Assessment pipeline: extraction -> LLM dimension scoring -> weighted scoring.

Invoked from a FastAPI BackgroundTask with its own DB session. Steps mirror
Layers 2-3 of the architecture: governance check + scoring engine, with evidence
captured for every dimension to support human-in-the-loop review.
"""

from __future__ import annotations

import logging
import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.assessment import Assessment, DimensionScore
from app.models.enums import AssessmentStatus, VendorStatus, Verdict
from app.models.rubric import RubricProfile
from app.models.vendor import Vendor, VendorDocument
from app.services.llm import score_dimension_with_llm
from app.services.scoring import score_assessment

logger = logging.getLogger(__name__)

_VERDICT_TO_VENDOR_STATUS = {
    Verdict.APPROVE: VendorStatus.APPROVED,
    Verdict.APPROVE_WITH_CONDITIONS: VendorStatus.APPROVED_WITH_CONDITIONS,
    Verdict.REJECT: VendorStatus.REJECTED,
}


def _collect_document_text(db: Session, vendor_id: uuid.UUID) -> str:
    docs = db.scalars(
        select(VendorDocument).where(VendorDocument.vendor_id == vendor_id)
    ).all()
    chunks = []
    for d in docs:
        if d.ocr_text:
            chunks.append(f"[{d.doc_type}]\n{d.ocr_text}")
    return "\n\n".join(chunks)


def run_assessment(db: Session, assessment_id: uuid.UUID) -> None:
    """Execute the full scoring pipeline for one assessment, persisting results."""
    assessment = db.scalar(
        select(Assessment)
        .where(Assessment.id == assessment_id)
        .options(selectinload(Assessment.rubric_profile).selectinload(RubricProfile.dimensions))
    )
    if assessment is None:
        logger.error("Assessment %s not found", assessment_id)
        return

    try:
        assessment.status = AssessmentStatus.EXTRACTING
        db.commit()

        document_text = _collect_document_text(db, assessment.vendor_id)
        profile = assessment.rubric_profile

        assessment.status = AssessmentStatus.SCORING
        db.commit()

        raw_scores: dict[str, int] = {}
        raw_extraction: dict[str, dict] = {}

        for dim in profile.dimensions:
            result = score_dimension_with_llm(
                dimension_label=dim.label,
                guidance_prompt=dim.guidance_prompt or "",
                scoring_criteria=dim.scoring_criteria or {},
                document_text=document_text,
            )
            raw_scores[str(dim.id)] = int(result["raw_score"])
            raw_extraction[dim.dimension_key] = result

        scoring = score_assessment(profile, raw_scores)

        # Persist per-dimension scores with their evidence folded in (Option A).
        for dr in scoring.dimension_results:
            extraction = raw_extraction.get(dr.dimension_key, {})
            snippet = extraction.get("evidence_snippet")
            evidence = (
                [
                    {
                        "quote": snippet,
                        "page": extraction.get("source_page"),
                        "document_id": None,
                        "unproven": bool(extraction.get("is_unattested", True)),
                        "llm_verified": not extraction.get("is_unattested", True),
                        "human_verified": False,
                    }
                ]
                if snippet
                else []
            )
            db.add(
                DimensionScore(
                    assessment_id=assessment.id,
                    dimension_id=uuid.UUID(dr.dimension_id),
                    raw_score=dr.raw_score,
                    weighted_contribution=dr.weighted_contribution,
                    rationale=extraction.get("rationale"),
                    evidence=evidence,
                    score_capped=dr.score_capped,
                    cap_reason=dr.cap_reason,
                )
            )

        assessment.weighted_score = scoring.weighted_score
        assessment.verdict = scoring.verdict
        assessment.score_capped = scoring.score_capped
        assessment.llm_extraction_raw = raw_extraction
        # High-risk verdicts and capped scores require a human gate before completion.
        assessment.status = (
            AssessmentStatus.AWAITING_REVIEW
            if scoring.score_capped or scoring.verdict != Verdict.APPROVE
            else AssessmentStatus.COMPLETED
        )
        if assessment.status == AssessmentStatus.COMPLETED:
            assessment.completed_at = datetime.now(timezone.utc)
            _sync_vendor_status(db, assessment)

        db.commit()
        logger.info(
            "Assessment %s scored: %.2f (%s, capped=%s)",
            assessment_id,
            scoring.weighted_score,
            scoring.verdict,
            scoring.score_capped,
        )
    except Exception:
        db.rollback()
        assessment = db.get(Assessment, assessment_id)
        if assessment:
            assessment.status = AssessmentStatus.FAILED
            db.commit()
        logger.exception("Assessment %s failed", assessment_id)
        raise


def _sync_vendor_status(db: Session, assessment: Assessment) -> None:
    vendor = db.get(Vendor, assessment.vendor_id)
    if vendor and assessment.verdict in _VERDICT_TO_VENDOR_STATUS:
        vendor.status = _VERDICT_TO_VENDOR_STATUS[assessment.verdict]


def finalize_review(db: Session, assessment: Assessment) -> None:
    """Apply human approval: mark completed and propagate verdict to the vendor."""
    assessment.status = AssessmentStatus.COMPLETED
    assessment.completed_at = datetime.now(timezone.utc)
    _sync_vendor_status(db, assessment)
    db.commit()
