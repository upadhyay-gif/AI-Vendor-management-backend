import uuid
from datetime import datetime

from pydantic import BaseModel

from app.schemas.common import ORMModel


class OrganisationCreate(BaseModel):
    name: str
    school_type: str | None = None
    edb_school_code: str | None = None
    subscription_tier: str = "free"


class OrganisationUpdate(BaseModel):
    name: str | None = None
    school_type: str | None = None
    edb_school_code: str | None = None
    subscription_tier: str | None = None


class OrganisationOut(ORMModel):
    id: uuid.UUID
    name: str
    school_type: str | None
    edb_school_code: str | None
    subscription_tier: str
    created_at: datetime
