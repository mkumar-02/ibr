from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from typing import Any, Optional

from pydantic import BaseModel, Field


class Benefit(BaseModel):
    id: int
    benefit_type: Optional[str] = None
    benefit_name: Optional[str] = None
    benefit_amount: Optional[Decimal] = None
    currency: Optional[str] = None
    benefit_quantity: Optional[int] = None
    benefit_date: Optional[datetime] = None
    external_benefit_id: Optional[str] = None


class Enrolment(BaseModel):
    id: int
    programme_code: str
    programme_name: str
    enrolment_status: str
    enrolment_date: Optional[datetime] = None
    status_change_date: Optional[datetime] = None
    source_system: Optional[str] = None
    benefits: list[Benefit] = Field(default_factory=list)


class BeneficiaryEnrolments(BaseModel):
    identifier_type: str
    identifier_value: str
    assistance_unit: Optional[str] = None
    display_name: Optional[str] = None
    enrolments: list[Enrolment] = Field(default_factory=list)


class EnrolledResult(BaseModel):
    identifier_type: str
    identifier_value: str
    programme_code: str
    enrolled: bool


def g2p_request(
    payload: dict[str, Any],
    *,
    sender_app_mnemonic: str = "openg2p-ibr-client",
    sender_app_url: str = "http://localhost",
    request_id: Optional[str] = None,
) -> dict[str, Any]:
    """Build a registry-platform-style G2P request envelope."""
    import uuid

    return {
        "request_header": {
            "sender_app_mnemonic": sender_app_mnemonic,
            "sender_app_url": sender_app_url,
            "request_id": request_id or str(uuid.uuid4()),
            "request_timestamp": datetime.now(UTC).isoformat(),
        },
        "request_body": {
            "request_payload": payload,
        },
    }


def g2p_response_payload(body: dict[str, Any]) -> Any:
    """Extract ``response_body.response_payload`` from a G2P response."""
    response_body = body.get("response_body") or {}
    return response_body.get("response_payload")
