import logging

from openg2p_fastapi_common.controller import BaseController

from ..config import Settings
from ..helpers import RequestResponseHelper
from ..schemas.staff import (
    BeneficiaryEnrolmentsResponse,
    BeneficiaryEnrolmentsResponseBody,
    GetBeneficiaryEnrolmentsRequest,
)
from ..services import EnrolmentService

_config = Settings.get_config()
_logger = logging.getLogger(_config.logging_default_logger_name)


class StaffController(BaseController):
    """Staff / registry read APIs (B+ consumer path).

    POST + G2P envelope, matching registry-platform staff API style.
    """

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._enrolment = EnrolmentService.get_component()
        self._rr = RequestResponseHelper.get_component()

        self.router.tags += ["staff"]
        self.router.prefix += "/ibr/v1"

        self.router.add_api_route(
            "/get_beneficiary_enrolments",
            self.get_beneficiary_enrolments,
            methods=["POST"],
            response_model=BeneficiaryEnrolmentsResponse,
        )

    async def get_beneficiary_enrolments(
        self,
        body: GetBeneficiaryEnrolmentsRequest,
    ) -> BeneficiaryEnrolmentsResponse:
        payload = self._rr.require_payload(body)
        result = await self._enrolment.get_beneficiary_enrolments(
            payload.identifier_type,
            payload.identifier_value,
        )
        return self._rr.construct_payload_response(
            body,
            result,
            BeneficiaryEnrolmentsResponseBody,
            BeneficiaryEnrolmentsResponse,
        )
