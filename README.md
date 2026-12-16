# OpenG2P Integrated Beneficiary Registry (IBR)

Cross-programme capability for who is enrolled where, and what benefits they have received — aligned with [DCI IBR v1.0.0](https://standards.spdci.org/standards/dci-standards/wip-integrated-beneficiary-registry-v1.0.0).

## Product shape

**IBR is an interface**, not a mandatory standalone database:

| Layer | Role |
|---|---|
| **registry-platform** | `IbrInterface` + DTOs (holds **no** IBR data) |
| **Implementations** | Domain registries (Farmer, NSR, Disability, Worker, …) and/or a dedicated IBR manifestation |
| **Topology** | **Pattern S** — one shared IBR instance · **Pattern E** — IBR embedded per registry · or hybrid |
| **PBMS** | Publishes / checks via IBR operations; routing config selects S vs E targets |

Normative design: [`docs/02-architecture.md`](docs/02-architecture.md) — **Feature Design Document**.

## Documentation

| Document | Description |
|---|---|
| [Overview](docs/01-overview.md) | Problem and scope |
| [Feature design](docs/02-architecture.md) | Interface, factory, Pattern S/E, E2E, checklist |
| [Domain model](docs/03-domain-model.md) | Logical entities |
| [DCI processes](docs/04-dci-processes.md) | PRS.IBR.01–04 |
| [APIs](docs/05-apis.md) | Ports + HTTP |
| [Integration](docs/06-integration.md) | PBMS + registries |
| [Roadmap](docs/07-roadmap.md) | Phases |
| [Open decisions](docs/08-open-decisions.md) | Decision log |
| [Glossary](docs/09-glossary.md) | Terms |

## Spec references

- [DCI IBR v1.0.0 (WIP)](https://standards.spdci.org/standards/dci-standards/wip-integrated-beneficiary-registry-v1.0.0)
- [OpenG2P roadmap](https://docs.openg2p.org/platform/roadmap)

## License

See [LICENSE](LICENSE).
