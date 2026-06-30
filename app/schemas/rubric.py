import uuid
from datetime import datetime

from pydantic import BaseModel

from app.schemas.common import ORMModel


class DimensionCreate(BaseModel):
    dimension_key: str
    label: str
    weight: float
    score_cap_trigger: int = 0
    scoring_criteria: dict | None = None
    guidance_prompt: str | None = None
    display_order: int = 0


class DimensionOut(ORMModel):
    id: uuid.UUID
    dimension_key: str
    label: str
    weight: float
    score_cap_trigger: int
    scoring_criteria: dict | None
    guidance_prompt: str | None
    display_order: int


class RubricProfileCreate(BaseModel):
    name: str
    approve_threshold: float = 4.5
    conditional_threshold: float = 3.0
    is_default: bool = False
    dimensions: list[DimensionCreate] = []


class RubricProfileOut(ORMModel):
    id: uuid.UUID
    org_id: uuid.UUID | None
    name: str
    approve_threshold: float
    conditional_threshold: float
    is_default: bool
    version: int
    created_at: datetime
    dimensions: list[DimensionOut] = []
