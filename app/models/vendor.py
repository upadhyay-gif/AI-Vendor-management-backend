import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, UUIDMixin


class Vendor(UUIDMixin, Base):
    __tablename__ = "vendors"

    org_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("organisations.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    website_url: Mapped[str | None] = mapped_column(String(512))
    hq_country: Mapped[str | None] = mapped_column(String(100))
    data_residency: Mapped[str | None] = mapped_column(String(100))
    # List of subprocessors: [{"name": ..., "purpose": ..., "country": ...}, ...]
    subprocessors: Mapped[list | None] = mapped_column(JSONB)
    risk_tier: Mapped[str | None] = mapped_column(String(50))
    status: Mapped[str] = mapped_column(String(50), default="pending", nullable=False)
    onboarded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    organisation: Mapped["Organisation"] = relationship(back_populates="vendors")  # noqa: F821
    users: Mapped[list["User"]] = relationship(back_populates="vendor")  # noqa: F821
    documents: Mapped[list["VendorDocument"]] = relationship(
        back_populates="vendor", cascade="all, delete-orphan"
    )
    assessments: Mapped[list["Assessment"]] = relationship(  # noqa: F821
        back_populates="vendor", cascade="all, delete-orphan"
    )


class VendorDocument(UUIDMixin, Base):
    __tablename__ = "vendor_documents"

    vendor_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("vendors.id", ondelete="CASCADE"), nullable=False
    )
    doc_type: Mapped[str] = mapped_column(String(50), nullable=False)
    storage_url: Mapped[str | None] = mapped_column(String(1024))
    ocr_text: Mapped[str | None] = mapped_column(Text)
    page_count: Mapped[int | None] = mapped_column(Integer)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    uploaded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    vendor: Mapped["Vendor"] = relationship(back_populates="documents")
