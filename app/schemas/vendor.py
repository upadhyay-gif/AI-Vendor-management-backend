import uuid
from datetime import datetime

from pydantic import BaseModel

from app.schemas.common import ORMModel


class VendorCreate(BaseModel):
    name: str
    website_url: str | None = None
    hq_country: str | None = None
    data_residency: str | None = None
    subprocessors: list | None = None


class VendorUpdate(BaseModel):
    name: str | None = None
    website_url: str | None = None
    hq_country: str | None = None
    data_residency: str | None = None
    subprocessors: list | None = None
    risk_tier: str | None = None
    status: str | None = None


class VendorOut(ORMModel):
    id: uuid.UUID
    org_id: uuid.UUID
    name: str
    website_url: str | None
    hq_country: str | None
    data_residency: str | None
    subprocessors: list | None
    risk_tier: str | None
    status: str
    onboarded_at: datetime


class DocumentCreate(BaseModel):
    doc_type: str
    storage_url: str | None = None
    ocr_text: str | None = None
    page_count: int | None = None


class DocumentOut(ORMModel):
    id: uuid.UUID
    vendor_id: uuid.UUID
    doc_type: str
    storage_url: str | None
    page_count: int | None
    is_verified: bool
    uploaded_at: datetime
