import httpx
import pytest
import respx

from openg2p_ibr_client import IBRClient


def _g2p_success(payload: dict) -> dict:
    return {
        "response_header": {
            "request_id": "req-1",
            "response_status": "SUCCESS",
            "response_error_code": "",
            "response_error_message": "",
            "response_timestamp": "2026-11-26T10:00:00",
        },
        "response_body": {"response_payload": payload},
    }


@pytest.mark.asyncio
@respx.mock
async def test_get_enrolments():
    respx.post("http://ibr.test/ibr/v1/get_beneficiary_enrolments").mock(
        return_value=httpx.Response(
            200,
            json=_g2p_success(
                {
                    "identifier_type": "UIN",
                    "identifier_value": "123",
                    "assistance_unit": "person",
                    "display_name": "Ada",
                    "enrolments": [
                        {
                            "id": 1,
                            "programme_code": "DISABILITY_CT",
                            "programme_name": "Disability CT",
                            "enrolment_status": "active",
                            "benefits": [],
                        }
                    ],
                }
            ),
        )
    )

    async with IBRClient("http://ibr.test") as client:
        data = await client.get_enrolments("123")

    assert data.identifier_value == "123"
    assert data.enrolments[0].programme_code == "DISABILITY_CT"


@pytest.mark.asyncio
@respx.mock
async def test_is_enrolled():
    respx.post("http://ibr.test/ibr/v1/enrolled").mock(
        return_value=httpx.Response(
            200,
            json=_g2p_success(
                {
                    "results": [
                        {
                            "identifier_type": "UIN",
                            "identifier_value": "123",
                            "programme_code": "DISABILITY_CT",
                            "enrolled": True,
                        }
                    ]
                }
            ),
        )
    )

    async with IBRClient("http://ibr.test") as client:
        assert await client.is_enrolled("123", "DISABILITY_CT") is True
