from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, CreatedAtMixin, UUIDMixin


class Organisation(UUIDMixin, CreatedAtMixin, Base):
    __tablename__ = "organisations"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    school_type: Mapped[str | None] = mapped_column(String(100))  # e.g. DSS, subsidised, private
    edb_school_code: Mapped[str | None] = mapped_column(String(50))
    subscription_tier: Mapped[str] = mapped_column(String(50), default="free", nullable=False)

    vendors: Mapped[list["Vendor"]] = relationship(back_populates="organisation")  # noqa: F821
    rubric_profiles: Mapped[list["RubricProfile"]] = relationship(  # noqa: F821
        back_populates="organisation"
    )
    users: Mapped[list["User"]] = relationship(back_populates="organisation")  # noqa: F821
