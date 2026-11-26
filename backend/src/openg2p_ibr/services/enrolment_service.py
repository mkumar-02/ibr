import logging

from openg2p_fastapi_common.service import BaseService
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from ..config import Settings
from ..db import async_session
from ..models import Beneficiary, Enrolment, Programme
from ..schemas.partner import EnrolledQueryItem, EnrolledResultItem, EnrolledResultPayload
from ..schemas.staff import BenefitOut, BeneficiaryEnrolmentsPayload, EnrolmentOut

_config = Settings.get_config()
_logger = logging.getLogger(_config.logging_default_logger_name)


class EnrolmentService(BaseService):
    """Enrolment checks (API.IBR.02) and staff/registry read queries."""

    async def check_enrolled(self, items: list[EnrolledQueryItem]) -> EnrolledResultPayload:
        yes_statuses = _config.enrolled_status_set
        results: list[EnrolledResultItem] = []

        async with async_session()() as session:
            for item in items:
                enrolled = False
                beneficiary = (
                    await session.execute(
                        select(Beneficiary).where(
                            Beneficiary.identifier_type == item.identifier_type,
                            Beneficiary.identifier_value == item.identifier_value,
                        )
                    )
                ).scalar_one_or_none()

                if beneficiary is not None:
                    programme = (
                        await session.execute(
                            select(Programme).where(Programme.programme_code == item.programme_code)
                        )
                    ).scalar_one_or_none()
                    if programme is not None:
                        enrolment = (
                            await session.execute(
                                select(Enrolment).where(
                                    Enrolment.beneficiary_id == beneficiary.id,
                                    Enrolment.programme_id == programme.id,
                                )
                            )
                        ).scalar_one_or_none()
                        if enrolment is not None and enrolment.enrolment_status.lower() in yes_statuses:
                            enrolled = True

                results.append(
                    EnrolledResultItem(
                        identifier_type=item.identifier_type,
                        identifier_value=item.identifier_value,
                        programme_code=item.programme_code,
                        enrolled=enrolled,
                    )
                )

        return EnrolledResultPayload(results=results)

    async def get_beneficiary_enrolments(
        self,
        identifier_type: str,
        identifier_value: str,
    ) -> BeneficiaryEnrolmentsPayload:
        async with async_session()() as session:
            beneficiary = (
                await session.execute(
                    select(Beneficiary)
                    .where(
                        Beneficiary.identifier_type == identifier_type,
                        Beneficiary.identifier_value == identifier_value,
                    )
                    .options(
                        selectinload(Beneficiary.enrolments).selectinload(Enrolment.programme),
                        selectinload(Beneficiary.enrolments).selectinload(Enrolment.benefits),
                    )
                )
            ).scalar_one_or_none()

            if beneficiary is None:
                return BeneficiaryEnrolmentsPayload(
                    identifier_type=identifier_type,
                    identifier_value=identifier_value,
                    enrolments=[],
                )

            enrolments_out = [
                EnrolmentOut(
                    id=enrolment.id,
                    programme_code=enrolment.programme.programme_code,
                    programme_name=enrolment.programme.programme_name,
                    enrolment_status=enrolment.enrolment_status,
                    enrolment_date=enrolment.enrolment_date,
                    status_change_date=enrolment.status_change_date,
                    source_system=enrolment.source_system,
                    benefits=[BenefitOut.model_validate(b) for b in enrolment.benefits],
                )
                for enrolment in beneficiary.enrolments
            ]

            return BeneficiaryEnrolmentsPayload(
                identifier_type=beneficiary.identifier_type,
                identifier_value=beneficiary.identifier_value,
                assistance_unit=beneficiary.assistance_unit,
                display_name=beneficiary.display_name,
                enrolments=enrolments_out,
            )
