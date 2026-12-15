# Architecture

> **Product shape: IBR as interface.**  
> Abstract contract in **registry-platform**; **implementations** live in domain registries and/or a dedicated IBR manifestation.  
> The interface **holds no data**. Storage topology is an implementation / country choice:  
> **Pattern S** (one shared IBR instance) or **Pattern E** (IBR embedded per registry) or a mix.

OpenG2P’s 2026 roadmap calls out finishing DCI IBR work alongside Disability Registry interoperability.

## Operating model

| Actor | Role toward IBR |
|---|---|
| PBMS / other SP-MIS (partners) | **Write** enrolments & benefits; call enrolment check |
| Registry / programme staff | **Read** programmes & benefits (panel or registry UI) |
| Field intake | Does **not** “register people into IBR” as a separate social registry |

IBR is a **cross-programme capability** (DCI processes), not a mandatory separate database product.

## Core idea

```
┌──────────────────────────────────────────────────────────┐
│              registry-platform (core)                    │
│   IbrInterface (abstract) + DTOs                         │
│   optional staff/partner routes → get_component()        │
│              ★ no IBR persistence ★                      │
└──────────────────────────┬───────────────────────────────┘
                           │ implemented by
     ┌─────────────────────┼─────────────────────┐
     ▼                     ▼                     ▼
┌─────────────┐     ┌─────────────┐       ┌─────────────┐
│ Farmer /    │     │ Dedicated   │       │ Country /   │
│ NSR / DR /  │     │ IBR domain  │       │ legacy      │
│ Worker …    │     │ (optional)  │       │ adapter     │
│ IbrService  │     │ IbrService  │       │             │
│ (own store) │     │ (own store) │       │             │
└─────────────┘     └─────────────┘       └─────────────┘
```

| Layer | Holds data? | Responsibility |
|---|---|---|
| `IbrInterface` (platform) | **No** | Ports + DTOs; optional HTTP façade |
| Domain / dedicated impl | **Yes** (if that deployable chooses to) | Persist enrolments/benefits however that registry defines |
| PBMS | Programme ops SoR | Calls IBR **operations** via HTTP; routing config selects target(s) |

## Deployment patterns (implementation choice)

Both are first-class. The abstract design does **not** prefer one.

### Pattern S — Single shared IBR

```
Farmer · NSR · Worker · Disability     (domain SRs)
        │         │
        │  read panels / identity
        ▼
┌───────────────────┐
│  One IBR instance │  ← dedicated manifestation implementing IbrInterface
│  (all benefit     │
│   / enrolment     │
│   facts)          │
└─────────▲─────────┘
          │ publish / check_enrolled
┌─────────┴─────────┐
│       PBMS        │  ← one
└───────────────────┘
```

- One cross-programme store  
- Domain registries may **only consume** (HTTP/client), not implement storage  
- PBMS uses a single IBR base URL  

### Pattern E — IBR per registry

```
┌────────────────┐  ┌────────────────┐  ┌────────────────┐
│ Farmer+IbrService│ │ NSR+IbrService │ │ Worker+IbrService│
└────────▲───────┘  └────────▲───────┘  └────────▲───────┘
         │                   │                   │
         └───────────────────┼───────────────────┘
                             │ programme → registry routing
                     ┌───────┴───────┐
                     │     PBMS      │
                     └───────────────┘
```

- Each domain extension implements `IbrInterface` and stores facts locally  
- PBMS routes by programme → registry endpoint  
- National “all programmes” view = optional fan-out / merge gateway  

### Hybrid

Some programmes publish to a shared IBR; others to an embedded registry IBR. Still one contract; config differs per programme.

## Platform placement

Mirror existing extension ports (e.g. `G2PIdGeneratorInterface`):

| Artifact | Location (conceptual) |
|---|---|
| `IbrInterface` + DTOs | `openg2p_registry_core/interfaces/` |
| Optional factory | Same package; resolve via `get_component()` / `REGISTRY_EXTENSION_MODULE` |
| HTTP routes | Registry staff/partner API controllers that delegate to the port |
| Concrete `IbrService` | Each extension: `…/ibr/ibr_service.py` registered in extension `Initializer` |

One process loads **one** extension (`REGISTRY_EXTENSION_MODULE`). Cross-instance behaviour is HTTP routing (PBMS / gateway), not multiple impls in one pod.

## Interface contract (capabilities)

Transport-agnostic ports (G2P/DCI envelopes belong in HTTP adapters):

**Write**

| Operation | DCI | Caller |
|---|---|---|
| `publish_updates` | PRS.IBR.02 / .03 | PBMS / SP-MIS |

**Read**

| Operation | DCI | Caller |
|---|---|---|
| `check_enrolled` | PRS.IBR.01 | PBMS eligibility |
| `get_enrolments` | Staff read | Registry UI / staff-api |
| (later) `search` / `subscribe` | COM.01–03 | Partners / analytics |

Idempotency: `external_enrolment_id`, `external_benefit_id`.  
`check_enrolled` returns **boolean only** (no benefit dump).

## Logical layers

```
┌─────────────────────────────────────────────────────────┐
│ Callers: PBMS · FR/NSR/DR UI · other SP-MIS             │
├─────────────────────────────────────────────────────────┤
│ IbrInterface (+ optional HTTP façade)                   │
│   publish_updates · check_enrolled · get_enrolments     │
├─────────────────────────────────────────────────────────┤
│ Implementation (Pattern S and/or E)                     │
│   Dedicated IBR registry  and/or  domain IbrService     │
├─────────────────────────────────────────────────────────┤
│ Persistence (owned by the implementing registry)        │
│   enrolments · benefits · programme refs · subject link │
└─────────────────────────────────────────────────────────┘
```

## Primary data flows

### 1. Publish (PBMS → IBR capability)

1. Enrolment approved or disbursement cycle completes in PBMS  
2. Celery worker calls IBR write API (shared URL **or** routed registry URL)  
3. Active `IbrService` persists facts in **that** registry’s store  
4. Ack with idempotent keys  

### 2. Enrolment check (PBMS ← IBR capability)

1. Eligibility needs “enrolled in programme X?”  
2. `check_enrolled` against shared IBR (**S**) or owning registry (**E**)  
3. Boolean only → apply inclusion/exclusion rules  

### 3. Staff panel (registry UI)

1. Open subject (farmer / individual / …)  
2. Resolve subject key (e.g. `foundational_id` / UIN)  
3. `get_enrolments` via in-process impl (**E**) or client to shared IBR (**S**)  
4. On failure: empty / unavailable — do not break core registry flows  

## Identity join

| Topic | Guidance |
|---|---|
| Person key | Foundational ID / UIN shared across PBMS, SRs, IBR impls |
| Programme key | PBMS `program_mnemonic` / programme_code |
| Pattern E routing | Programme → registry endpoint map in PBMS (or shared config) |

## What this architecture is not

| Not | Why |
|---|---|
| A mandatory standalone `ibr_db` product | Storage is an impl concern (S or E) |
| A second social registry | Domain SRs remain potential-eligible / sectoral SoR |
| A replacement for PBMS | PBMS remains programme ops SoR |
| Multi-impl in one pod | One `REGISTRY_EXTENSION_MODULE` per process |
