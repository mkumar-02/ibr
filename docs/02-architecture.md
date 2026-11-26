# Architecture

> **Chosen product shape: B+** — standalone IBR service as system of record; FR / NSR / DR extensions **read** it.  
> Other options (A, A′, B, C) remain documented in [Architecture options](10-architecture-options.md) for history and comparison.  
> Decision recorded in [Open decisions — Decision 0](08-open-decisions.md#0-product-shape-where-ibr-lives).

OpenG2P’s 2026 roadmap calls out finishing DCI IBR work alongside Disability Registry interoperability.

## Operating model

| Actor | Role toward IBR |
|---|---|
| PBMS / other SP-MIS (partners) | **Write** enrolments & benefits; call `/enrolled` |
| Registry / programme staff | **Read** via panels in NSR / FR / DR (and optional IBR staff API) |
| Field intake | Does **not** register people into IBR |

IBR is a **cross-programme ledger**, not a social registry and not PBMS.

## System context (B+)

```
┌──────────────────┐   read eligibility    ┌─────────────────┐
│ Social Registry  │◀──────────────────────│      PBMS       │
│ NSR / Farmer /   │                       │    (SP-MIS)     │
│ Disability / …   │                       └────────┬────────┘
└────────▲─────────┘                                │
         │                                          │ PRS.IBR.02 / .03
         │ PRS.IBR.04                               │ POST …/enrollment/updates
         │ + staff UI read (ibr-client)             │
         │                                          ▼
         │                                 ┌─────────────────┐
         └─────────────────────────────────│  IBR service    │
                                           │  (ledger SoR)   │
                                           └────────┬────────┘
                                                    │
                          PRS.IBR.01 / search       │
                          POST …/enrolled           │
                                                    ▼
                                           ┌─────────────────┐
                                           │ Other SP-MIS /  │
                                           │ analytics /     │
                                           │ policy tools    │
                                           └─────────────────┘
```

## Runtime components

Same packaging as Consent Manager / Partner Management:

| Component | Path | Responsibility |
|---|---|---|
| IBR backend | `backend/` (`openg2p_ibr` on `openg2p-fastapi-common`) | Partner + staff APIs by `IBR_API_AUDIENCE` |
| Partner routes | `PartnerController` | `/ibr/v1/enrollment/updates`, `/ibr/v1/enrolled` |
| Staff routes | `StaffController` | `/ibr/v1/beneficiaries/{id}/enrolments` |
| `openg2p-ibr-client` | `client/` | HTTP client for FR/NSR/DR |
| Container | `docker/ibr-api/` | migrate + gunicorn |
| Helm | `deployment/charts/openg2p-ibr/` | partner-api + staff-api, postgres-init, keycloak-init |
| PostgreSQL | `ibr_db` | Beneficiary, Programme, Enrolment, Benefit |

## Logical layers

```
┌─────────────────────────────────────────────────────────┐
│ Registry staff UI (NSR / FR / DR)                        │
│   “Programmes & benefits” panel → ibr-client             │
├─────────────────────────────────────────────────────────┤
│ IBR service APIs                                         │
│   Partner: updates, enrolled   Staff: read by id         │
├─────────────────────────────────────────────────────────┤
│ Domain services                                          │
│   ingest · enrolment check · beneficiary query           │
├─────────────────────────────────────────────────────────┤
│ Persistence                                              │
│   beneficiaries · programmes · enrolments · benefits     │
└─────────────────────────────────────────────────────────┘
```

## Primary data flows

### 1. Publish (PBMS → IBR)

1. PBMS builds beneficiary + enrolment + benefit payloads after a cycle or status change.
2. PBMS calls `POST /ibr/v1/enrollment/updates`.
3. IBR upserts rows idempotently; acknowledges receipt.

### 2. Enrolment check (PBMS → IBR)

1. PBMS calls `POST /ibr/v1/enrolled`.
2. IBR returns yes/no (default: Active + Reinstated).

### 3. Staff read (Registry → IBR)

1. Staff opens a person/household in NSR/FR/DR.
2. Registry backend calls `ibr-client` with UIN / household id.
3. IBR staff API returns enrolments and benefits; registry does **not** persist them as SoR.

### 4. Analysis (IBR → SR)

Optional later (PRS.IBR.04): join IBR subjects with SR attributes without copying SR into IBR.

## Repository layout (B+)

```
ibr/
├── docs/
├── backend/                         # openg2p_ibr (fastapi-common Initializer)
├── client/                          # openg2p_ibr_client
├── docker/ibr-api/Dockerfile
├── deployment/charts/openg2p-ibr/
├── docker-compose.yml
└── README.md
```

## Non-goals

- Embedding benefit SoR inside FR/NSR/DR
- Making IBR the disbursement executor
- Full Registry Gen2 manifestation (Option A/A′ — deferred; see options brief)
- Hard dependency on full DCI envelope crypto in the first vertical slice (auth hooks are stubbed; B2 library adoption follows)
