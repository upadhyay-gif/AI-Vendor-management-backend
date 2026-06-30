"""Idempotent seeding of the platform-wide default rubric profile."""

import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.rubric import RubricDimension, RubricProfile
from app.services.default_rubric import DEFAULT_DIMENSIONS, DEFAULT_PROFILE


def ensure_default_rubric(db: Session, org_id: uuid.UUID | None = None) -> RubricProfile:
    """Create the global default rubric profile if it does not already exist."""
    existing = db.scalar(
        select(RubricProfile).where(
            RubricProfile.is_default.is_(True), RubricProfile.org_id.is_(org_id)
        )
    )
    if existing:
        return existing

    profile = RubricProfile(
        org_id=org_id,
        dimension_weights={d["dimension_key"]: d["weight"] for d in DEFAULT_DIMENSIONS},
        **DEFAULT_PROFILE,
    )
    db.add(profile)
    db.flush()

    for order, d in enumerate(DEFAULT_DIMENSIONS):
        db.add(RubricDimension(profile_id=profile.id, display_order=order, **d))

    db.commit()
    db.refresh(profile)
    return profile
