# openg2p-ibr (backend)

Integrated Beneficiary Registry API — OpenG2P platform service layout (same pattern as Consent Manager / Partner Management).

Built on [`openg2p-fastapi-common`](https://github.com/openg2p/openg2p-fastapi-common): `Initializer`, `BaseController`, `BaseService`, shared async DB engine.

## Layout

```
backend/
├── pyproject.toml
├── .env.example
├── tests/
└── src/openg2p_ibr/
    ├── main.py              # entry: migrate / gunicorn app
    ├── app.py               # Initializer (services + controllers by audience)
    ├── config.py            # Settings (env prefix IBR_)
    ├── db.py                # async_session() → fastapi-common engine
    ├── controllers/         # PartnerController, StaffController
    ├── services/            # IngestService, EnrolmentService
    ├── models/
    └── schemas/
```

## API audiences

| `IBR_API_AUDIENCE` | Controllers |
|---|---|
| `partner` | `POST /ibr/v1/enrollment/updates`, `POST /ibr/v1/enrolled` |
| `staff` | `POST /ibr/v1/get_beneficiary_enrolments` |
| `all` (default) | both |

All of the above use the OpenG2P G2P envelope (`request_header` / `request_body` → `response_header` / `response_body`), same as registry-platform.

## Develop

```bash
# From repo root, with a venv
pip install -e "../openg2p-fastapi-common/openg2p-fastapi-common"
pip install -e "./backend[test]"
pytest backend/tests

# Or via docker compose (Postgres)
docker compose up --build
```

OpenAPI: http://localhost:8000/docs · Health: `GET /ping`

## Config

See [`.env.example`](.env.example). Common fields come from fastapi-common (`IBR_DB_*`, `IBR_NO_OF_WORKERS`, …).
