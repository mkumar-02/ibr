from datetime import datetime, timezone

from openg2p_fastapi_common.models import BaseORMModel
from sqlalchemy import DateTime, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Programme(BaseORMModel):
    __tablename__ = "programmes"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    programme_code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    programme_name: Mapped[str] = mapped_column(String(256), nullable=False)
    programme_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    implementing_institution: Mapped[str | None] = mapped_column(String(256), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow
    )

    enrolments: Mapped[list["Enrolment"]] = relationship(back_populates="programme")  # noqa: F821
