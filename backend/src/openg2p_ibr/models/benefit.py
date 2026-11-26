from datetime import datetime, timezone
from decimal import Decimal

from openg2p_fastapi_common.models import BaseORMModel
from sqlalchemy import DateTime, ForeignKey, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Benefit(BaseORMModel):
    __tablename__ = "benefits"
    __table_args__ = (
        UniqueConstraint("enrolment_id", "external_benefit_id", name="uq_benefit_enrolment_external"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    enrolment_id: Mapped[int] = mapped_column(ForeignKey("enrolments.id"), nullable=False, index=True)
    benefit_type: Mapped[str | None] = mapped_column(String(64), nullable=True)
    benefit_name: Mapped[str | None] = mapped_column(String(256), nullable=True)
    benefit_amount: Mapped[Decimal | None] = mapped_column(Numeric(18, 4), nullable=True)
    currency: Mapped[str | None] = mapped_column(String(8), nullable=True)
    benefit_quantity: Mapped[int | None] = mapped_column(nullable=True)
    benefit_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    external_benefit_id: Mapped[str | None] = mapped_column(String(128), nullable=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    enrolment: Mapped["Enrolment"] = relationship(back_populates="benefits")  # noqa: F821
