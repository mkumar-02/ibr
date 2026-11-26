import logging

from openg2p_fastapi_common.controller import BaseController

from ..config import Settings
from ..helpers import RequestResponseHelper
from ..schemas.partner import (
    EnrolledRequest,
    EnrolledResponse,
    EnrolledResponseBody,
    EnrolmentUpdatesRequest,
    EnrolmentUpdatesResponse,
    EnrolmentUpdatesResponseBody,
)
from ..services import EnrolmentService, IngestService

_config = Settings.get_config()
_logger = logging.getLogger(_config.logging_default_logger_name)


class PartnerController(BaseController):
    """Partner-facing DCI IBR write/check APIs (PBMS / SP-MIS).

    Request/response bodies use the OpenG2P G2P envelope
    (``request_header`` / ``request_body`` → ``response_header`` / ``response_body``)
    as in registry-platform staff/partner APIs.
    """

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._ingest = IngestService.get_component()
        self._enrolment = EnrolmentService.get_component()
        self._rr = RequestResponseHelper.get_component()

        self.router.tags += ["partner"]
        self.router.prefix += "/ibr/v1"

        self.router.add_api_route(
            "/enrollment/updates",
            self.enrollment_updates,
            methods=["POST"],
            response_model=EnrolmentUpdatesResponse,
        )
        self.router.add_api_route(
            "/enrolled",
            self.enrolled,
            methods=["POST"],
            response_model=EnrolledResponse,
        )

    async def enrollment_updates(self, body: EnrolmentUpdatesRequest) -> EnrolmentUpdatesResponse:
        """API.IBR.01 — receive enrolment / benefit updates from SP-MIS."""
        payload = self._rr.require_payload(body)
        result = await self._ingest.apply_updates(payload.items)
        return self._rr.construct_payload_response(
            body,
            result,
            EnrolmentUpdatesResponseBody,
            EnrolmentUpdatesResponse,
        )

    async def enrolled(self, body: EnrolledRequest) -> EnrolledResponse:
        """API.IBR.02 — yes/no enrolment check for a programme."""
        payload = self._rr.require_payload(body)
        result = await self._enrolment.check_enrolled(payload.items)
        return self._rr.construct_payload_response(
            body,
            result,
            EnrolledResponseBody,
            EnrolledResponse,
        )
