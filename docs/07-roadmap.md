# Roadmap

Documentation-first. Implementation follows once open decisions are locked.

Aligned with OpenG2P platform roadmap: **finish DCI IBR work in 2026**.

## Phase 0 — Spec & product docs _(current)_

**Goal:** Shared understanding before code; **choose product shape**.

- [x] Problem framing vs Social Registry and PBMS
- [x] Shared architecture context + [architecture options](10-architecture-options.md)
- [x] Domain model mapped to DCI objects
- [x] Process mapping PRS.IBR.01–04
- [x] API and integration contracts
- [x] Lock [Decision 0](08-open-decisions.md#0-product-shape-where-ibr-lives) as **B+**
- [ ] Lock remaining open decisions (1–7, 9)
- [ ] Pin DCI schema / OpenAPI commit SHAs used as normative input
- [ ] Stakeholder review (product, registry, PBMS, country implementers)

**Exit:** Decision 0 closed — Phase 1 scaffolds `service/` + `client/`.

---

## Phase 1 — Write path (PRS.IBR.02 + PRS.IBR.03)

**Goal:** IBR can receive and store enrolments and benefits from PBMS.

Deliverables (B+):

- [x] Platform-service layout (`backend/` + `docker/` + `deployment/`) on `openg2p-fastapi-common`
- [x] Domain tables: Beneficiary, Programme, Enrolment, Benefit
- [x] `POST /ibr/v1/enrollment/updates`
- [x] Idempotent benefit ingest + acknowledgement
- [x] `POST /ibr/v1/get_beneficiary_enrolments` (registry/staff read, G2P envelope)
- [x] `openg2p-ibr-client` for FR/NSR/DR
- [x] Helm chart (partner-api + staff-api, postgres-init, keycloak-init, optional IAM register)
- [x] Integration guide: registry consumer + PBMS publisher ([06-integration](06-integration.md))
- [ ] Helm publish workflow + Rancher catalog entry
- [ ] Group/Member assistance units
- [ ] PBMS core publisher (Celery helper + enrolment/benefit workers; Bridge pattern)
- [ ] pbms-connectors chart env + identifier mapping only
- [ ] First registry panel (e.g. Farmer Registry `1.2` extension + staff-ui card)
- [ ] Partner auth via Partner Management

**Exit:** A completed PBMS disbursement cycle appears correctly in IBR; re-publish does not duplicate; one registry can display enrolments.

---

## Phase 2 — Enrolment check (PRS.IBR.01)

**Goal:** Eligibility can ask “enrolled in programme X?” safely.

Deliverables:

- `POST /enrolled` (individual + batch)
- Status policy for what counts as “yes”
- PBMS eligibility rule integration (at least one reference rule)
- Partner audit of checks

**Exit:** Eligibility list generation can exclude/include based on IBR without receiving extra PII.

---

## Phase 3 — Search, events, multi-publisher

**Goal:** Full DCI read/interop surface.

Deliverables:

- DCI sync/async search with outbound templates
- Subscribe / notify for enrolment and benefit events
- Second publisher path (second PBMS or external SP-MIS stub)
- Overlap / multi-programme staff views

**Exit:** Partners can search and subscribe; two publishers coexist with `source_system` provenance.

---

## Phase 4 — Analysis (PRS.IBR.04) and product polish

**Goal:** Coverage and equity analysis without turning IBR into SR.

Deliverables:

- Analysis job pattern: IBR subjects × SR attributes
- Dashboards or export contracts for M&E
- Beneficiary portal (optional): own enrolments/benefits
- Hardening: retention, consent edge cases, load tests on batch ingest

**Exit:** Country can answer coverage / overlap questions with documented pipelines.

---

## Dependency order

```
Phase 0 docs/decisions
        │
        ▼
Phase 1 write path  ───▶  Phase 2 /enrolled
        │                        │
        └──────────┬─────────────┘
                   ▼
            Phase 3 search/events
                   │
                   ▼
            Phase 4 analysis/polish
```

## Non-goals for early phases

- Replacing PBMS beneficiary lists
- Full BI warehouse product (IBR feeds analysis; it is not the warehouse)
- Payment initiation from IBR
- Automatic SR→IBR socio-economic mirroring

## Tracking

Prefer GitLab issues / milestones (OpenG2P convention) with labels such as `ibr`, `dci`, `phase-1`. Reference issues as `#<n>` in commits and MRs when implementation starts.
