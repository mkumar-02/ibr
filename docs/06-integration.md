# Integration

How PBMS and domain registries use the **IBR interface**. Storage topology is **Pattern S** (shared IBR) or **Pattern E** (per-registry) — implementation choice. Normative detail: [Feature Design Document](02-architecture.md).

## Integration map

```
┌────────────────────┐         ┌────────────────────┐
│  Domain registries │         │   Partner systems  │
│  FR / NSR / DR / … │         │  other SP-MIS, BI  │
└─────────┬──────────┘         └─────────▲──────────┘
          │ get_enrolments               │ search / subscribe (later)
          │ (local impl or client)       │
          ▼                              │
┌───────────────────────────────────────────────────┐
│              IbrInterface (no data)               │
│     implemented by shared IBR and/or each SR      │
└───────────────────────▲───────────────────────────┘
                        │ publish_updates / check_enrolled
┌───────────────────────┴───────────────────────────┐
│  PBMS (primary SP-MIS)  ·  other SP-MIS publishers│
└───────────────────────────────────────────────────┘
```

---

## Platform + domain registries

### Contract in registry-platform

- `IbrInterface` + DTOs + `IbrFactory` in core (`interfaces/`) — same discovery model as Functional ID Generation  
- Optional HTTP controllers on staff/partner API that call `IbrFactory.get_ibr()`  
- Loaded extension selected by `REGISTRY_EXTENSION_MODULE`  

### Domain registries (farmer, nsr, disability, worker, …)

Either:

1. **Implement** `IbrService(BaseService, IbrInterface)` and persist locally (**Pattern E** or hybrid), or  
2. **Consume** a shared IBR via HTTP/client for panels (**Pattern S**), without storing benefit SoR locally  

**Rules**

- Do not invent a parallel non-interface API for the same operations  
- On IBR/read failure: degrade panel — do not break core registry flows  
- Domain socio-economic SoR stays in the domain registry; IBR facts are enrolment/benefit facts only  

### Dedicated IBR manifestation (optional, Pattern S)

A Gen2-style extension whose primary job is to implement `IbrInterface` and hold the national (or programme-cluster) ledger. Domain SRs then act as readers.

---

## PBMS → IBR (publish)

PBMS is the main OpenG2P **publisher**. It calls IBR **operations**; it does not embed registry tables.

### When to publish

| Event in PBMS | Process | Operation |
|---|---|---|
| Enrolment approved | PRS.IBR.03 | `publish_updates` (status) |
| Disbursement / delivery batch complete | PRS.IBR.02 | `publish_updates` (benefits) |
| Suspension / exit / reinstate | PRS.IBR.03 | `publish_updates` (status) |

Prefer Celery/async workers (Bridge-like), not synchronous Odoo UI calls.

### Routing

| Mode | Config |
|---|---|
| **Pattern S** | Single `ibr.base_url` |
| **Pattern E** | Map `programme_code` / `target_registry` → registry IBR base URL |
| **Hybrid** | Per-programme: shared vs registry URL |

### Correlation ids

- `programme_code` ← `program_mnemonic`  
- `external_enrolment_id` ← stable key (program + list + registrant)  
- `external_benefit_id` ← disbursement line id  
- `identifier_value` ← foundational_id / UIN via registry adapters  

### PBMS repos

| Repo | Role |
|---|---|
| [openg2p/pbms](https://github.com/openg2p/pbms) | Publisher helper, workers, routing config, Helm env |
| [openg2p/pbms-connectors](https://github.com/openg2p/pbms-connectors) | Identifier mapping / register connector wiring only — not a second IBR contract |

---

## PBMS → IBR (enrolment check)

| Concern | Guidance |
|---|---|
| Latency | Batch `check_enrolled`; avoid per-row chatty calls |
| Pattern E | Route to registry that owns the programme (or documented fan-out) |
| Response | Boolean only |

---

## Registry UI → IBR (staff read)

| Pattern | How panel loads data |
|---|---|
| **E** | In-process `IbrInterface.get_component().get_enrolments(...)` |
| **S** | HTTP/client to shared IBR `get_enrolments` |

Join key: subject `foundational_id` / UIN (same as publish).

---

## IBR → Social Registry (analysis)

PRS.IBR.04: analysis jobs may query SR Partner APIs for attributes. Do **not** bulk-copy SR socio-economic fields into IBR enrolment/benefit stores as a standing second SR.

---

## Other SP-MIS

- Onboard as partners  
- Same `publish_updates` / `check_enrolled` operations  
- Tag `source_system`  
- Route like PBMS (S or E)  

---

## Identity and matching

| Topic | Proposal |
|---|---|
| Primary person key | Foundational ID / UIN |
| Household key | Household functional id when assistance unit is household |
| Conflicts | Quarantine; do not merge silently |

---

## Security checklist

- [ ] Partner auth on write / enrolled check (production)  
- [ ] Staff auth on read  
- [ ] Least-privilege scopes  
- [ ] Audit: who published / who queried  
- [ ] PII minimisation in logs  

---

## What not to integrate

| Anti-pattern | Why |
|---|---|
| IBR abstract layer with its own mandatory DB | Contradicts interface design |
| PBMS writing benefit SoR into random SR tables without `IbrInterface` | Forks the contract |
| Synchronous IBR HTTP from Odoo approve buttons | Use async workers |
| Assuming Pattern S code paths when country runs E (or vice versa) without config | Breaks routing |
