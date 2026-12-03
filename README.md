# OpenG2P Integrated Beneficiary Registry (IBR)

Cross-programme ledger of who is enrolled where, and what benefits they have received.

**Product shape: B+** — standalone OpenG2P platform service is the system of record; Social Registry manifestations (NSR, Farmer, Disability, …) **read** it via `openg2p-ibr-client`. PBMS / SP-MIS **write** enrolments and benefits.

Aligned with [DCI IBR v1.0.0](https://standards.spdci.org/standards/dci-standards/wip-integrated-beneficiary-registry-v1.0.0). Other architecture options remain in [docs/10-architecture-options.md](docs/10-architecture-options.md).

## Repository layout

Matches other OpenG2P platform services (Consent Manager, Partner Management, …):

| Path | Role |
|---|---|
| [`backend/`](backend/) | Python API (`openg2p_ibr`) on `openg2p-fastapi-common` |
| [`client/`](client/) | `openg2p_ibr_client` for FR/NSR/DR extensions |
| [`docker/ibr-api/`](docker/ibr-api/) | API container image |
| [`deployment/charts/openg2p-ibr/`](deployment/charts/openg2p-ibr/) | Helm chart (partner-api + staff-api) |
| [`docs/`](docs/) | Product, DCI, and decision docs |
| `docker-compose.yml` | Local Postgres + API |

## Quick start

```bash
docker compose up --build
# API: http://localhost:8000/docs
# Health: GET /ping
```

Local (editable) develop:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e "../openg2p-fastapi-common/openg2p-fastapi-common"   # or from git
pip install -e "./backend[test]" -e "./client[dev]"
pytest backend/tests client/tests
```

## Documentation

| Document | Description |
|---|---|
| [Overview](docs/01-overview.md) | Problem and scope |
| [Architecture (B+)](docs/02-architecture.md) | Chosen shape and flows |
| [Architecture options](docs/10-architecture-options.md) | A / A′ / B / B+ / C retained |
| [Domain model](docs/03-domain-model.md) | Entities |
| [DCI processes](docs/04-dci-processes.md) | PRS.IBR.01–04 |
| [APIs](docs/05-apis.md) | Endpoints |
| [Integration](docs/06-integration.md) | How registries consume IBR; how PBMS publishes (core vs connectors) |
| [Roadmap](docs/07-roadmap.md) | Phases |
| [Open decisions](docs/08-open-decisions.md) | Decision log |
| [Glossary](docs/09-glossary.md) | Terms |

## Spec references

- [DCI IBR v1.0.0 (WIP)](https://standards.spdci.org/standards/dci-standards/wip-integrated-beneficiary-registry-v1.0.0)
- [Creating a new platform service](https://docs.openg2p.org/platform/platform-services/creating-a-new-service)
- [OpenG2P roadmap](https://docs.openg2p.org/platform/roadmap)

## License

See [LICENSE](LICENSE).
