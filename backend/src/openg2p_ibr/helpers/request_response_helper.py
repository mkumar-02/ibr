from __future__ import annotations

from datetime import datetime
from typing import Any, Optional, TypeVar

from openg2p_fastapi_common.errors.http_exceptions import BadRequestError
from openg2p_fastapi_common.schemas import (
    G2PRequest,
    G2PResponse,
    G2PResponseBody,
    G2PResponseHeader,
    G2PResponseStatus,
)
from openg2p_fastapi_common.service import BaseService

ResponseT = TypeVar("ResponseT", bound=G2PResponse)
ResponseBodyT = TypeVar("ResponseBodyT", bound=G2PResponseBody)


class RequestResponseHelper(BaseService):
    """Build registry-platform-style G2P success/error envelopes."""

    def require_payload(self, request: G2PRequest) -> Any:
        payload = request.request_body.request_payload if request.request_body else None
        if payload is None:
            raise BadRequestError(message="request_payload is required")
        return payload

    def construct_payload_response(
        self,
        request: G2PRequest,
        response_payload: Any,
        response_body_type: type[ResponseBodyT],
        response_type: type[ResponseT],
    ) -> ResponseT:
        return response_type(
            response_header=G2PResponseHeader(
                request_id=request.request_header.request_id,
                response_status=G2PResponseStatus.SUCCESS,
                response_error_code="",
                response_error_message="",
                response_timestamp=datetime.now(),
            ),
            response_body=response_body_type(
                pagination_response=None,
                response_payload=response_payload,
            ),
        )

    def construct_error_response(
        self,
        error: Exception,
        request: Optional[G2PRequest] = None,
        *,
        error_code: str = "IBR-400",
    ) -> G2PResponse:
        message = getattr(error, "message", None) or str(error) or "Unexpected error"
        code = getattr(error, "code", None) or error_code
        request_id = ""
        if request is not None and getattr(request, "request_header", None) is not None:
            request_id = request.request_header.request_id
        return G2PResponse(
            response_header=G2PResponseHeader(
                request_id=request_id,
                response_status=G2PResponseStatus.ERROR,
                response_error_code=str(code),
                response_error_message=str(message),
                response_timestamp=datetime.now(),
            ),
            response_body=G2PResponseBody(pagination_response=None, response_payload=None),
        )
