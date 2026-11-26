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
# Domain payloads
# ---------------------------------------------------------------------------


class BenefitOut(BaseModel):
    id: int
    benefit_type: Optional[str] = None
    benefit_name: Optional[str] = None
    benefit_amount: Optional[Decimal] = None
    currency: Optional[str] = None
    benefit_quantity: Optional[int] = None
    benefit_date: Optional[datetime] = None
    external_benefit_id: Optional[str] = None

    model_config = {"from_attributes": True}


class EnrolmentOut(BaseModel):
    id: int
    programme_code: str
    programme_name: str
    enrolment_status: str
    enrolment_date: Optional[datetime] = None
    status_change_date: Optional[datetime] = None
    source_system: Optional[str] = None
    benefits: List[BenefitOut] = Field(default_factory=list)


class GetBeneficiaryEnrolmentsPayload(BaseModel):
    identifier_type: str = "UIN"
    identifier_value: str


class BeneficiaryEnrolmentsPayload(BaseModel):
    identifier_type: str
    identifier_value: str
    assistance_unit: Optional[str] = None
    display_name: Optional[str] = None
    enrolments: List[EnrolmentOut] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# G2P envelopes
# ---------------------------------------------------------------------------


class GetBeneficiaryEnrolmentsRequestBody(G2PRequestBody):
    request_payload: GetBeneficiaryEnrolmentsPayload


class GetBeneficiaryEnrolmentsRequest(G2PRequest):
    request_body: GetBeneficiaryEnrolmentsRequestBody


class BeneficiaryEnrolmentsResponseBody(G2PResponseBody):
    response_payload: Optional[BeneficiaryEnrolmentsPayload] = None


class BeneficiaryEnrolmentsResponse(G2PResponse):
    response_body: Optional[BeneficiaryEnrolmentsResponseBody] = None
