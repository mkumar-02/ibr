# IBR documentation

OpenG2P Integrated Beneficiary Registry — **interface-first** design: abstract contract in registry-platform; implementations in domain registries and/or a dedicated IBR manifestation; Pattern **S** (shared) or **E** (per-registry) by implementation.

Primary design artifact: **[IBR Interface — Feature Design Document](02-architecture.md)**.

## Reading order

1. [Overview](01-overview.md) — why IBR exists
2. [Feature design](02-architecture.md) — interface, factory, Pattern S/E, E2E flows, config checklist
3. [Open decisions](08-open-decisions.md) — Decision 0 = Interface; remaining choices
4. [Domain model](03-domain-model.md) — logical facts implementations may store
5. [DCI processes](04-dci-processes.md) — PRS.IBR.01–04
6. [APIs](05-apis.md) — envelope + path details
7. [Integration](06-integration.md) — PBMS + registries
8. [Roadmap](07-roadmap.md) — phases
9. [Glossary](09-glossary.md) — terms

## External references

- [DCI IBR v1.0.0](https://standards.spdci.org/standards/dci-standards/wip-integrated-beneficiary-registry-v1.0.0)  
- [DCI IBR schemas](https://github.com/spdci/schemas/tree/main/extensions/ibr/v1)  
- [OpenG2P Farmer Registry](https://github.com/openg2p/farmer-registry)  
- [OpenG2P PBMS](https://github.com/openg2p/pbms) · [PBMS connectors](https://github.com/openg2p/pbms-connectors)  
- [OpenG2P roadmap](https://docs.openg2p.org/platform/roadmap)
