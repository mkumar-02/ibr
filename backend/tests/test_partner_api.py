from __future__ import annotations

from datetime import UTC, datetime
from uuid import uuid4

import pytest


def _g2p(payload: dict) -> dict:
    return {
        "request_header": {
            "sender_app_mnemonic": "pytest",
            "sender_app_url": "http://test",
            "request_id": str(uuid4()),
            "request_timestamp": datetime.now(UTC).isoformat(),
        },
        "request_body": {"request_payload": payload},
    }


def _payload(response_json: dict):
    assert response_json["response_header"]["response_status"] == "SUCCESS"
    return response_json["response_body"]["response_payload"]


@pytest.mark.asyncio
async def test_ping(app_client):
    response = await app_client.get("/ping")
    assert response.status_code == 200
    assert response.json() == "pong"


@pytest.mark.asyncio
async def test_enrollment_updates_and_enrolled(app_client):
    payload = {
        "items": [
            {
                "identifier_type": "UIN",
                "identifier_value": "1234567890",
                "display_name": "Ada Example",
                "programme_code": "DISABILITY_CT",
                "programme_name": "Disability Cash Transfer",
                "enrolment_status": "active",
                "source_system": "pbms-demo",
                "external_enrolment_id": "enr-1",
                "benefits": [
                    {
                        "benefit_type": "cash",
                        "benefit_name": "Monthly grant",
                        "benefit_amount": "100.00",
                        "currency": "USD",
                        "external_benefit_id": "disb-1",
                    }
                ],
            }
        ]
    }
    update = await app_client.post("/ibr/v1/enrollment/updates", json=_g2p(payload))
    assert update.status_code == 200
    body = _payload(update.json())
    assert body["accepted"] == 1
    assert body["failed"] == 0

    again = await app_client.post("/ibr/v1/enrollment/updates", json=_g2p(payload))
    assert again.status_code == 200
    assert _payload(again.json())["accepted"] == 1

    enrolled = await app_client.post(
        "/ibr/v1/enrolled",
        json=_g2p(
            {
                "items": [
                    {
                        "identifier_type": "UIN",
                        "identifier_value": "1234567890",
                        "programme_code": "DISABILITY_CT",
                    },
                    {
                        "identifier_type": "UIN",
                        "identifier_value": "1234567890",
                        "programme_code": "OTHER",
                    },
                ]
            }
        ),
    )
    assert enrolled.status_code == 200
    results = _payload(enrolled.json())["results"]
    assert results[0]["enrolled"] is True
    assert results[1]["enrolled"] is False


@pytest.mark.asyncio
async def test_staff_read_enrolments(app_client):
    await app_client.post(
        "/ibr/v1/enrollment/updates",
        json=_g2p(
            {
                "items": [
                    {
                        "identifier_value": "999",
                        "programme_code": "EDU001",
                        "programme_name": "Education Aid",
                        "enrolment_status": "active",
                        "benefits": [
                            {
                                "benefit_type": "voucher",
                                "benefit_amount": "50",
                                "currency": "USD",
                                "external_benefit_id": "v-1",
                            }
                        ],
                    }
                ]
            }
        ),
    )

    response = await app_client.post(
        "/ibr/v1/get_beneficiary_enrolments",
        json=_g2p({"identifier_type": "UIN", "identifier_value": "999"}),
    )
    assert response.status_code == 200
    data = _payload(response.json())
    assert data["identifier_value"] == "999"
    assert len(data["enrolments"]) == 1
    assert data["enrolments"][0]["programme_code"] == "EDU001"
    assert len(data["enrolments"][0]["benefits"]) == 1
