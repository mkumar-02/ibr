"""Integration tests for the IBR backend.

Env must be set before importing the app (Settings are read once).
Uses SQLite for a fast local vertical slice; Postgres is used in docker-compose.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

# Must run before any openg2p_ibr / fastapi-common Settings import.
_DB = Path(__file__).resolve().parent / "_test_ibr.db"
if _DB.exists():
    _DB.unlink()

os.environ["IBR_DB_DATASOURCE"] = f"sqlite+aiosqlite:///{_DB}"
os.environ["IBR_DB_DRIVER"] = "sqlite+aiosqlite"
os.environ["IBR_API_AUDIENCE"] = "all"
os.environ["IBR_PARTNER_AUTH_ENABLED"] = "false"
os.environ.setdefault("IBR_LOGGING_LEVEL", "WARNING")
os.environ["IBR_SECURITY_HEADERS_ENABLED"] = "false"

from openg2p_fastapi_common.context import component_registry  # noqa: E402
from openg2p_ibr.app import Initializer  # noqa: E402
from openg2p_ibr.models import Benefit, Beneficiary, Enrolment, Programme  # noqa: E402
from openg2p_fastapi_common.ping import PingInitializer  # noqa: E402


@pytest_asyncio.fixture
async def app_client():
    # Reset component registry so Initializer can re-bind services/controllers.
    component_registry.clear()

    initializer = Initializer()
    PingInitializer()
    app = initializer.return_app()

    for model in (Beneficiary, Programme, Enrolment, Benefit):
        await model.create_migrate()

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
