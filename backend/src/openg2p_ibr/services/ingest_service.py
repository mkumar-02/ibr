import logging

from openg2p_fastapi_common.service import BaseService
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..config import Settings
from ..db import async_session
from ..models import Benefit, Beneficiary, Enrolment, Programme
from ..schemas.partner import EnrolmentUpdateItem, EnrolmentUpdatesResultPayload

_config = Settings.get_config()
_logger = logging.getLogger(_config.logging_default_logger_name)


class IngestService(BaseService):
    """Apply SP-MIS / PBMS enrolment and benefit updates (API.IBR.01)."""

    async def apply_updates(self, items: list[EnrolmentUpdateItem]) -> EnrolmentUpdatesResultPayload:
        accepted = 0
        errors: list[str] = []

        async with async_session()() as session:
            for index, item in enumerate(items):
                try:
                    if not item.identifier_value or not item.programme_code:
                        raise ValueError("identifier_value and programme_code are required")
                    beneficiary = await self._get_or_create_beneficiary(session, item)
                    programme = await self._get_or_create_programme(session, item)
                    enrolment = await self._upsert_enrolment(session, beneficiary, programme, item)
                    await self._upsert_benefits(session, enrolment, item)
                    accepted += 1
                except Exception as exc:  # noqa: BLE001
                    _logger.warning("ingest item[%s] failed: %s", index, exc)
                    errors.append(f"item[{index}]: {exc}")
            await session.commit()

        return EnrolmentUpdatesResultPayload(accepted=accepted, failed=len(errors), errors=errors)

    async def _get_or_create_beneficiary(
        self, session: AsyncSession, item: EnrolmentUpdateItem
    ) -> Beneficiary:
        result = await session.execute(
            select(Beneficiary).where(
                Beneficiary.identifier_type == item.identifier_type,
                Beneficiary.identifier_value == item.identifier_value,
            )
        )
        beneficiary = result.scalar_one_or_none()
        if beneficiary is None:
            beneficiary = Beneficiary(
                identifier_type=item.identifier_type,
                identifier_value=item.identifier_value,
                assistance_unit=item.assistance_unit,
                display_name=item.display_name,
            )
            session.add(beneficiary)
            await session.flush()
        else:
            if item.display_name:
                beneficiary.display_name = item.display_name
            if item.assistance_unit:
                beneficiary.assistance_unit = item.assistance_unit
        return beneficiary

    async def _get_or_create_programme(self, session: AsyncSession, item: EnrolmentUpdateItem) -> Programme:
        result = await session.execute(
            select(Programme).where(Programme.programme_code == item.programme_code)
        )
        programme = result.scalar_one_or_none()
        if programme is None:
            programme = Programme(
                programme_code=item.programme_code,
                programme_name=item.programme_name or item.programme_code,
            )
            session.add(programme)
            await session.flush()
        elif item.programme_name:
            programme.programme_name = item.programme_name
        return programme

    async def _upsert_enrolment(
        self,
        session: AsyncSession,
        beneficiary: Beneficiary,
        programme: Programme,
        item: EnrolmentUpdateItem,
    ) -> Enrolment:
        result = await session.execute(
            select(Enrolment).where(
                Enrolment.beneficiary_id == beneficiary.id,
                Enrolment.programme_id == programme.id,
            )
        )
        enrolment = result.scalar_one_or_none()
        if enrolment is None:
            enrolment = Enrolment(
                beneficiary_id=beneficiary.id,
                programme_id=programme.id,
                enrolment_status=item.enrolment_status.lower(),
                enrolment_date=item.enrolment_date,
                status_change_date=item.status_change_date or item.enrolment_date,
                source_system=item.source_system,
                external_enrolment_id=item.external_enrolment_id,
            )
            session.add(enrolment)
            await session.flush()
        else:
            enrolment.enrolment_status = item.enrolment_status.lower()
            if item.enrolment_date:
                enrolment.enrolment_date = item.enrolment_date
            if item.status_change_date:
                enrolment.status_change_date = item.status_change_date
            if item.source_system:
                enrolment.source_system = item.source_system
            if item.external_enrolment_id:
                enrolment.external_enrolment_id = item.external_enrolment_id
        return enrolment

    async def _upsert_benefits(
        self, session: AsyncSession, enrolment: Enrolment, item: EnrolmentUpdateItem
    ) -> None:
        for benefit_in in item.benefits:
            if benefit_in.external_benefit_id:
                existing = await session.execute(
                    select(Benefit).where(
                        Benefit.enrolment_id == enrolment.id,
                        Benefit.external_benefit_id == benefit_in.external_benefit_id,
                    )
                )
                if existing.scalar_one_or_none() is not None:
                    continue
            session.add(
                Benefit(
                    enrolment_id=enrolment.id,
                    benefit_type=benefit_in.benefit_type,
                    benefit_name=benefit_in.benefit_name,
                    benefit_amount=benefit_in.benefit_amount,
                    currency=benefit_in.currency,
                    benefit_quantity=benefit_in.benefit_quantity,
                    benefit_date=benefit_in.benefit_date,
                    external_benefit_id=benefit_in.external_benefit_id,
                )
            )
