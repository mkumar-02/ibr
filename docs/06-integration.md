# Integration

How IBR connects to PBMS, Social Registries, and partner systems.

**Decision 0 = B+:** IBR is a standalone SoR. PBMS **publishes**; registries **read** via `openg2p-ibr-client`. Same or different cluster is irrelevant — only the base URL matters.

## Integration map

```
┌────────────────────┐         ┌────────────────────┐
│  Social Registries │         │   Partner systems  │
│  NSR / Farmer / DR │         │  other SP-MIS, BI  │
└─────────┬──────────┘         └─────────▲──────────┘
          │ analysis (IBR.04)            │ search / subscribe
          │ + staff read (B+)            │
          ▼                              │
┌───────────────────────────────────────────────────┐
│                        IBR                        │
│              (enrolment / benefit SoR)            │
│   partner-api: /enrollment/updates, /enrolled     │
│   staff-api:   /get_beneficiary_enrolments        │
└───────────────────────▲───────────────────────────┘
                        │ publish (Celery / Bridge-like)
┌───────────────────────┴───────────────────────────┐
│  PBMS (primary SP-MIS)  ·  other SP-MIS publishers│
└───────────────────────────────────────────────────┘
```

Payloads use the OpenG2P G2P envelope (`request_header` / `request_body` → `response_header` / `response_body`). See [APIs](05-apis.md).

How registries attach depends on [Decision 0](08-open-decisions.md#0-product-shape-where-ibr-lives) — see [Architecture options](10-architecture-options.md).

---

## How registries should use IBR (B+ consumer)

FR / NSR / DR **consume** IBR; they do not own benefit facts.

### Target flow

```
Staff UI (registry-platform staff-ui)
  → Next.js BFF
    → Registry staff-api (extension)
      → openg2p-ibr-client
        → IBR staff-api  POST /ibr/v1/get_beneficiary_enrolments
```

| Concern | Guidance |
|---|---|
| Join key | Person: `foundational_id` / UIN → IBR `identifier_value` (`identifier_type=UIN`). Household: functional id when assistance unit is household. |
| Client | `openg2p-ibr-client` in the **registry staff-api** (or BFF), not the browser |
| Deploy | IBR may be same cluster (`http://ibr-staff-api`) or remote (`https://ibr-staff-api.…`) — configure `IBR_BASE_URL` / extension setting |
| UI | Read-only “Programmes & benefits” panel/card on the subject detail page |
| Failure | On IBR timeout/5xx show empty / unavailable; registry core flows must still work |
| SoR | **Do not** add authoritative `programmes` / `benefits` tables in the registry |

PBMS publishes to **IBR only**, not into each registry’s domain tables. A display-only cache in the registry API is optional ([Decision 9](08-open-decisions.md)); it must stay non-authoritative.

### Farmer Registry (`1.2` / [openg2p/farmer-registry](https://github.com/openg2p/farmer-registry))

FR is a thin extension over registry-platform (`REGISTRY_EXTENSION_MODULE=openg2p_registry_farmer_extension`). Staff UI comes from the **platform** image (not forked in the farmer chart by default).

| Layer | Where | What to add |
|---|---|---|
| Dependency | `farmer-extension/pyproject.toml` | `openg2p-ibr-client` |
| Config | `farmer-extension/.../config.py` | `ibr_base_url`, `ibr_enabled` (env prefix `registry_extensions_` → e.g. `REGISTRY_EXTENSIONS_IBR_BASE_URL`) |
| Service + controller | `farmer-extension` | Resolve farmer by `internal_record_id` → read `foundational_id` → `IBRClient.get_enrolments(...)`; expose e.g. `POST /ibr/get_beneficiary_enrolments` |
| Wire-up | `farmer-extension/.../app.py` | Register service + `Controller().post_init()` |
| Helm | `helm/openg2p-farmer-registry/values.yaml` | `registry.staffApi.envVars.REGISTRY_EXTENSIONS_IBR_BASE_URL` |
| Image | Rebuild `openg2p-farmer-registry-staff-api` | Extension install already in `docker/staff-api/Dockerfile` |
| UI panel | **registry-platform** `staff-ui` (preferred) | Card/tab next to Change Request / Version History + BFF route to FR staff-api; or fork staff-ui image and override `registry.staffUi.image` |

**NSR / DR:** same pattern in their extension packages + shared staff-ui panel gated by register type.

### Rules

- Registries must **not** copy reference-extension local programme tables as SoR (Option C)
- Cooperative / membership registers in FR are **not** SP programme enrolments
- Do not call IBR from the browser (credentials, G2P envelope, Python client)

If Decision 0 were **A / A′ / B**, staff would read IBR via IBR’s own UI/API instead (or as well).

---

## How PBMS should publish to IBR

PBMS is the main OpenG2P **publisher**. IBR never invents benefit facts; it records what SP-MIS reports.

Repos: [openg2p/pbms](https://github.com/openg2p/pbms) (platform) and [openg2p/pbms-connectors](https://github.com/openg2p/pbms-connectors) (registry layer). IBR publish is **Bridge-like outbound**, not a new `target_registry`.

### Core vs connectors

| Repo | IBR responsibility |
|---|---|
| **pbms** (platform) | `IbrHelper`, Celery beat/workers, publish status fields, worker config + platform Helm env |
| **pbms-connectors** | Thin: map farmer/household/… → UIN / `foundational_id` / display name; pass `IBR_BASE_URL` through the installable chart |

Do **not** put the full publisher only in connectors, and do **not** HTTP-post to IBR synchronously from Odoo approve buttons.

### When to publish

| Event in PBMS | DCI process | IBR call | Payload focus |
|---|---|---|---|
| Enrolment approved (`approved_final_enrolment`) | PRS.IBR.03 | `POST /ibr/v1/enrollment/updates` | Status `active` (+ identifiers, programme) |
| Disbursement / delivery cycle (batch) completed | PRS.IBR.02 | same | `benefits[]` |
| Suspension / exit / graduation / death | PRS.IBR.03 | same | New status + date |
| Reinstatement / renewal | PRS.IBR.03 | same | New status + date |
| (Optional) eligibility needs other-programme membership | PRS.IBR.01 | `POST /ibr/v1/enrolled` | Batch yes/no |

Target IBR **partner-api** (same or remote cluster — configure base URL).

### Recommended shape in pbms core

Mirror G2P Bridge under Celery workers:

1. **Helper** — `core/.../helpers/ibr_helper.py` (next to `g2p_bridge_helper.py`)
   - `publish_enrollment_updates(items)` → partner `/ibr/v1/enrollment/updates`
   - `check_enrolled(items)` → partner `/ibr/v1/enrolled` (optional)
   - G2P envelope; `source_system` e.g. `pbms`
2. **Config** — workers Settings (`env_prefix=bg_task_celery_workers_`):
   - `ibr_base_url` → `BG_TASK_CELERY_WORKERS_IBR_BASE_URL`
   - `ibr_enabled`, `ibr_source_system`
3. **Status columns** (recommended) on beneficiary list — e.g. `ibr_enrolment_publish_status`, `ibr_benefit_publish_status` (`pending` / `complete` / `failed`), polled like other bg-task statuses
4. **Beat + workers**
   - Enrolment: when list reaches `approved_final_enrolment`, set pending → worker publishes
   - Benefits: after `disbursement_worker` marks batch complete (prefer cycle-aligned batches), publish benefits
5. **Correlation ids**
   - `programme_code` ← `program_mnemonic`
   - `external_enrolment_id` ← stable key (program + list + registrant)
   - `external_benefit_id` ← disbursement line id
   - `identifier_value` ← registry `foundational_id` via adapters

Hook points (illustrative paths in pbms):

- Enrolment flip: `odoo/g2p_pbms/models/beneficiary_list/beneficiary_list.py` (`action_approve_stage`), `bgtask_summary_wizard.py` (`approve_final_enrollment`)
- Benefit publish: after `core/.../tasks/disbursement_worker.py` sets batch `complete`
- Optional `/enrolled`: eligibility path in `beneficiary_list_worker` (batch, not per-row chatty)

### pbms-connectors (thin)

- Per-register mapping if core needs a cleaner identifier/display helper
- Install chart values pass-through, e.g.:

```yaml
pbms:
  celeryWorkers:
    envVars:
      BG_TASK_CELERY_WORKERS_IBR_BASE_URL: "https://ibr-partner-api.example.org"
      BG_TASK_CELERY_WORKERS_IBR_ENABLED: "true"
```

### Configuration checklist

- IBR Partner API base URL (cluster DNS or external host)
- Enable flag; programme code = PBMS `program_mnemonic`
- Which terminal disbursement states trigger benefit publish
- Which enrolment statuses map to CD.IBR.01 / IBR “enrolled” set
- Partner credentials / signing (when Partner Management auth is on)

### Failure and replay

- Retries with idempotent keys (`external_enrolment_id`, `external_benefit_id`)
- Dead-letter / failed status visible to operators
- Ability to re-publish a cycle without duplicating benefits

### PBMS → IBR (enrolment check)

During eligibility list generation (or interactive enrolment), PBMS may call `/enrolled` when rules depend on other-programme membership.

| Concern | Guidance |
|---|---|
| Latency | Prefer batch `/enrolled` for list generation, not per-row sync in tight loops |
| Caching | Short-lived cache optional; status can change — document TTL |
| Rule DSL | Eligibility rules reference programme codes IBR understands |

### Suggested implementation order (PBMS)

1. Core helper + config + Helm URL (smoke both partner endpoints)
2. Enrolment publish on `approved_final_enrolment`
3. Benefit publish after disbursement batch complete
4. Optional `/enrolled` in eligibility
5. Connectors: identifier mapping + chart env only

---

## IBR → Social Registry (analysis)

For PRS.IBR.04:

1. Analytics or IBR job identifies subjects of interest from IBR (e.g. all Active in programme X).
2. Job searches SR Partner API for allowed attributes (income, disability, education, …).
3. Join happens in the analysis layer; durable IBR tables stay enrolment/benefit focused.

Do **not** bulk-copy SR socio-economic fields into Beneficiary as a standing store.

---

## Other SP-MIS → IBR

IBR must accept publishers beyond OpenG2P PBMS (departmental systems, legacy SP-MIS):

- Onboard each publisher as a Partner
- Assign partner-scoped write permissions to `/enrollment/updates`
- Tag every Enrolment/Benefit with `source_system`
- Resolve identity via agreed identifier types (UIN, etc.)

## Partners reading IBR

| Consumer | Typical APIs |
|---|---|
| Another programme’s SP-MIS | `/enrolled`, optional search |
| National M&E / BI | Search, subscriptions, bulk extract under policy |
| Policy / planning tools | Aggregates (may be via analytics warehouse fed from IBR) |

Access controlled by Partner Management, scopes, and consent where person-level data is returned.

## Identity and matching

| Topic | Proposal |
|---|---|
| Primary person key | Foundational ID / UIN as used across OpenG2P registries |
| Household key | Household functional id from NSR (or country equivalent) |
| Assistance unit | Explicit on each Beneficiary / Enrolment |
| Conflicts | Same UIN, conflicting demographics → quarantine for staff resolution; do not merge silently |

## Security checklist

- [ ] mTLS or equivalent for Partner API in production profiles
- [ ] Signed envelopes / Partner Management auth when enabled
- [ ] Least-privilege partner scopes (write updates ≠ full search)
- [ ] Audit: who published what batch; who queried `/enrolled`
- [ ] PII minimisation in logs and analytics extracts
- [ ] Retention policy for raw inbound payloads

## What not to integrate (baseline)

| Anti-pattern | Why |
|---|---|
| IBR pulls live from Bridge payment APIs | Bridge is payment execution; PBMS already owns disbursement state |
| Bidirectional sync of full beneficiary lists PBMS ↔ IBR | Diverges systems of record; use push of facts only |
| Embedding IBR DB views inside PBMS Odoo | Couples deployables; use APIs |
| Storing benefit SoR inside FR/NSR/DR | Fragments the ledger; breaks DCI IBR vs SR split (Option C) |
| Synchronous IBR HTTP from Odoo approve buttons | Use Celery status + worker (same as Bridge) |
| Treating IBR as a PBMS `target_registry` | IBR is a partner publish target, not a register adapter |
