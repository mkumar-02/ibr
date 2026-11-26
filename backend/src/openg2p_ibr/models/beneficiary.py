from datetime import datetime, timezone

from openg2p_fastapi_common.models import BaseORMModel
from sqlalchemy import DateTime, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Beneficiary(BaseORMModel):
    __tablename__ = "beneficiaries"
    __table_args__ = (
        UniqueConstraint("identifier_type", "identifier_value", name="uq_beneficiary_identifier"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    identifier_type: Mapped[str] = mapped_column(String(64), nullable=False, default="UIN")
    identifier_value: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    assistance_unit: Mapped[str] = mapped_column(String(32), nullable=False, default="person")
    display_name: Mapped[str | None] = mapped_column(String(256), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow
    )

    enrolments: Mapped[list["Enrolment"]] = relationship(back_populates="beneficiary")  # noqa: F821
