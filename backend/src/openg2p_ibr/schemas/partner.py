from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import List, Optional

from openg2p_fastapi_common.schemas import (
    G2PRequest,
    G2PRequestBody,
    G2PResponse,
    G2PResponseBody,
)
from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Domain payloads (live under request_body.request_payload / response_payload)
# ---------------------------------------------------------------------------


class BenefitIn(BaseModel):
    benefit_type: Optional[str] = None
    benefit_name: Optional[str] = None
    benefit_amount: Optional[Decimal] = None
    currency: Optional[str] = None
    benefit_quantity: Optional[int] = None
    benefit_date: Optional[datetime] = None
    external_benefit_id: Optional[str] = None


class EnrolmentUpdateItem(BaseModel):
    """One beneficiary enrolment (+ optional benefits) from SP-MIS / PBMS."""

    identifier_type: str = "UIN"
    identifier_value: str
    assistance_unit: str = "person"
    display_name: Optional[str] = None
    programme_code: str
    programme_name: Optional[str] = None
    enrolment_status: str = "active"
    enrolment_date: Optional[datetime] = None
    status_change_date: Optional[datetime] = None
    source_system: Optional[str] = None
    external_enrolment_id: Optional[str] = None
    benefits: List[BenefitIn] = Field(default_factory=list)


class EnrolmentUpdatesPayload(BaseModel):
    items: List[EnrolmentUpdateItem]


class EnrolmentUpdatesResultPayload(BaseModel):
    accepted: int
    failed: int
    errors: List[str] = Field(default_factory=list)


class EnrolledQueryItem(BaseModel):
    identifier_type: str = "UIN"
    identifier_value: str
    programme_code: str


class EnrolledPayload(BaseModel):
    items: List[EnrolledQueryItem]


class EnrolledResultItem(BaseModel):
    identifier_type: str
    identifier_value: str
    programme_code: str
    enrolled: bool


class EnrolledResultPayload(BaseModel):
    results: List[EnrolledResultItem]


# ---------------------------------------------------------------------------
# G2P envelopes (registry-platform / fastapi-common pattern)
# ---------------------------------------------------------------------------


class EnrolmentUpdatesRequestBody(G2PRequestBody):
    request_payload: EnrolmentUpdatesPayload


class EnrolmentUpdatesRequest(G2PRequest):
    request_body: EnrolmentUpdatesRequestBody


class EnrolmentUpdatesResponseBody(G2PResponseBody):
    response_payload: Optional[EnrolmentUpdatesResultPayload] = None


class EnrolmentUpdatesResponse(G2PResponse):
    response_body: Optional[EnrolmentUpdatesResponseBody] = None


class EnrolledRequestBody(G2PRequestBody):
    request_payload: EnrolledPayload


class EnrolledRequest(G2PRequest):
    request_body: EnrolledRequestBody


class EnrolledResponseBody(G2PResponseBody):
    response_payload: Optional[EnrolledResultPayload] = None


class EnrolledResponse(G2PResponse):
    response_body: Optional[EnrolledResponseBody] = None
