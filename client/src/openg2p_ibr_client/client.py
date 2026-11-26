from __future__ import annotations

import httpx

from openg2p_ibr_client.models import (
    BeneficiaryEnrolments,
    EnrolledResult,
    g2p_request,
    g2p_response_payload,
)


class IBRClient:
    """Read-oriented client for registry extensions (B+).

    FR / NSR / DR staff backends use this to load programmes & benefits
    without storing them as system of record. Calls use the OpenG2P G2P
    envelope (``request_header`` / ``response_header``).
    """

    def __init__(
        self,
        base_url: str,
        *,
        api_prefix: str = "/ibr/v1",
        timeout: float = 10.0,
        transport: httpx.AsyncBaseTransport | None = None,
        sender_app_mnemonic: str = "openg2p-ibr-client",
        sender_app_url: str = "http://localhost",
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._api_prefix = api_prefix.rstrip("/")
        self._sender_app_mnemonic = sender_app_mnemonic
        self._sender_app_url = sender_app_url
        self._client = httpx.AsyncClient(
            base_url=self._base_url,
            timeout=timeout,
            transport=transport,
        )

    async def aclose(self) -> None:
        await self._client.aclose()

    async def __aenter__(self) -> IBRClient:
        return self

    async def __aexit__(self, *args) -> None:
        await self.aclose()

    def _envelope(self, payload: dict) -> dict:
        return g2p_request(
            payload,
            sender_app_mnemonic=self._sender_app_mnemonic,
            sender_app_url=self._sender_app_url,
        )

    async def get_enrolments(
        self,
        identifier_value: str,
        *,
        identifier_type: str = "UIN",
    ) -> BeneficiaryEnrolments:
        response = await self._client.post(
            f"{self._api_prefix}/get_beneficiary_enrolments",
            json=self._envelope(
                {
                    "identifier_type": identifier_type,
                    "identifier_value": identifier_value,
                }
            ),
        )
        response.raise_for_status()
        payload = g2p_response_payload(response.json())
        return BeneficiaryEnrolments.model_validate(payload)

    async def is_enrolled(
        self,
        identifier_value: str,
        programme_code: str,
        *,
        identifier_type: str = "UIN",
    ) -> bool:
        results = await self.check_enrolled(
            [
                {
                    "identifier_type": identifier_type,
                    "identifier_value": identifier_value,
                    "programme_code": programme_code,
                }
            ]
        )
        return bool(results and results[0].enrolled)

    async def check_enrolled(self, items: list[dict]) -> list[EnrolledResult]:
        response = await self._client.post(
            f"{self._api_prefix}/enrolled",
            json=self._envelope({"items": items}),
        )
        response.raise_for_status()
        payload = g2p_response_payload(response.json()) or {}
        return [EnrolledResult.model_validate(r) for r in payload.get("results", [])]
