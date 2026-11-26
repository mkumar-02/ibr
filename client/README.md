# openg2p-ibr-client

HTTP client for registry manifestations (NSR, Farmer, Disability, …) to **read** enrolments and benefits from the IBR service.

Part of the **B+** architecture: registries never store benefit facts as system of record. Requests use the OpenG2P G2P envelope (`request_header` / `response_header`).

## Usage

```python
from openg2p_ibr_client import IBRClient

async with IBRClient("http://localhost:8000") as ibr:
    profile = await ibr.get_enrolments("1234567890", identifier_type="UIN")
    for enrolment in profile.enrolments:
        print(enrolment.programme_code, enrolment.enrolment_status, len(enrolment.benefits))

    yes = await ibr.is_enrolled("1234567890", "DISABILITY_CT")
```
## Install

```bash
pip install -e ".[dev]"
pytest
```

## Integration notes for FR / NSR / DR

1. Add this package as a dependency of the registry staff API (or UI BFF).
2. Configure `IBR_BASE_URL` (or equivalent) in the manifestation Helm values.
3. Render a “Programmes & benefits” panel from `get_enrolments`.
4. On IBR outage, show a degraded empty state — do not write local benefit SoR tables.
