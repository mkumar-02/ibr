from datetime import datetime, timezone

from openg2p_fastapi_common.models import BaseORMModel
from sqlalchemy import DateTime, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Enrolment(BaseORMModel):
    __tablename__ = "enrolments"
    __table_args__ = (
        UniqueConstraint("beneficiary_id", "programme_id", name="uq_enrolment_beneficiary_programme"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    beneficiary_id: Mapped[int] = mapped_column(ForeignKey("beneficiaries.id"), nullable=False, index=True)
    programme_id: Mapped[int] = mapped_column(ForeignKey("programmes.id"), nullable=False, index=True)
    enrolment_status: Mapped[str] = mapped_column(String(32), nullable=False, default="active")
    enrolment_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status_change_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    source_system: Mapped[str | None] = mapped_column(String(128), nullable=True)
    external_enrolment_id: Mapped[str | None] = mapped_column(String(128), nullable=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow
    )

    beneficiary: Mapped["Beneficiary"] = relationship(back_populates="enrolments")  # noqa: F821
    programme: Mapped["Programme"] = relationship(back_populates="enrolments")  # noqa: F821
    benefits: Mapped[list["Benefit"]] = relationship(back_populates="enrolment")  # noqa: F821
