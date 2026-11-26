# APIs

IBR’s external API surface follows DCI common methods plus IBR-specific endpoints. Normative definitions live in:

- [DCI IBR API section](https://standards.spdci.org/standards/dci-standards/wip-integrated-beneficiary-registry-v1.0.0/ibr/1.-crvs/api)
- [spdci/standards](https://github.com/spdci/standards) (`ibr_api_v1.0.0.yaml` when published in release/src)
- [spdci/schemas `extensions/ibr/v1`](https://github.com/spdci/schemas/tree/main/extensions/ibr/v1)

**Decision 0 = B+:** implemented as an OpenG2P platform service (`backend/`, package `openg2p_ibr` on `openg2p-fastapi-common`) under prefix `/ibr/v1`. Registry extensions read via `openg2p-ibr-client`. Partner JWS via Partner Management is a follow-up (auth currently optional/off for local Phase 1).

## OpenG2P payload envelope

Staff and partner IBR routes use the same G2P envelope as registry-platform (from `openg2p-fastapi-common`):

```json
{
  "request_header": {
    "sender_app_mnemonic": "pbms",
    "sender_app_url": "https://pbms.example",
    "request_id": "uuid",
    "request_timestamp": "2026-11-26T10:00:00"
  },
  "request_body": {
    "request_payload": { }
  }
}
```

```json
{
  "response_header": {
    "request_id": "uuid",
    "response_status": "SUCCESS",
    "response_error_code": "",
    "response_error_message": "",
    "response_timestamp": "2026-11-26T10:00:01"
  },
  "response_body": {
    "response_payload": { }
  }
}
```

Domain fields live only under `request_payload` / `response_payload` (snake_case).

## Endpoints IBR implements

### API.IBR.01 — SYN Enrolment / updates

| | |
|---|---|
| Path | `POST /ibr/v1/enrollment/updates` |
| Implemented by | IBR |
| Called by | SP-MIS / PBMS |
| Purpose | Receive enrolment updates and benefit publications |

**Supports:** PRS.IBR.02 (benefits), PRS.IBR.03 (status changes).

**`request_payload`:** `{ "items": [ EnrolmentUpdateItem, ... ] }` where each item includes identifier, programme, enrolment status/dates, and optional `benefits[]`.

**`response_payload`:** `{ "accepted", "failed", "errors" }`.

**OpenG2P notes:**

- Prefer batch requests aligned to PBMS disbursement cycles
- Require idempotency keys (`external_benefit_id`, `external_enrolment_id`)
- Validate programme codes against Programme catalogue (or auto-register with provenance)
- Persist raw envelope reference in object storage for replay/audit when useful

---

### API.IBR.02 — SYN Enrolled

| | |
|---|---|
| Path | `POST /ibr/v1/enrolled` |
| Implemented by | IBR |
| Called by | SP-MIS / PBMS |
| Purpose | Answer whether a subject is enrolled in a specific programme |

**Supports:** PRS.IBR.01.

**`request_payload`:** `{ "items": [ { identifier_type, identifier_value, programme_code }, ... ] }`

**`response_payload`:** `{ "results": [ { ..., "enrolled": true|false }, ... ] }`

**OpenG2P notes:**

- Define which statuses count as “enrolled” (default proposal: `Active` and `Reinstated`; confirm in [open decisions](08-open-decisions.md))
- Support batch checks for eligibility list generation
- Log requester partner id for audit without storing unnecessary PII in logs
---

### API.COM.01 — SYN / ASY Search

| | |
|---|---|
| Paths (OpenG2P pattern) | `POST /dci/registry/sync/search`, `POST /dci/registry/async/search` |
| Implemented by | IBR Partner API |
| Called by | Partners, analytics, other SP systems |
| Purpose | Search beneficiary / enrolment / benefit records |

Same envelope, signing, and consent patterns as existing Registry DCI search (see OpenG2P Partner Register Search docs).

**Sync:** return signed response envelope.  
**Async:** acknowledge, then publish `on-search` via WebSub.

**Searchable entities (planned):** Beneficiary, Enrolment, Benefit, Programme (via allowlisted fields and outbound templates).

---

### API.COM.02 — Event Subscription

Subscribe to IBR change topics (e.g. enrolment status changes, new benefits) via WebSub / DCI subscription methods already used by Registry.

### API.COM.03 — Event Notification

Notify subscribers when subscribed events occur (outgestion pipeline).

### API.COM.04 — SYN / ASY Status

Poll or async-complete status of long-running search / ingest operations.

---

## Endpoints IBR consumes

| Target | API | Process |
|---|---|---|
| Social Registry Partner API | API.COM.01 Search | PRS.IBR.04 |
| (Optional) Disability / Farmer registries | Domain search | Analysis enrichment |

IBR does **not** call PBMS to pull benefits in the baseline design; PBMS **pushes** to IBR. A pull-based reconciler may be added later as an operational tool, not as the primary DCI path.

---

## Staff and Beneficiary portals

Not part of the DCI standard, but expected product surfaces. Staff routes follow registry-platform conventions (POST + G2P envelope):

| Path | Audience | Initial scope |
|---|---|---|
| `POST /ibr/v1/get_beneficiary_enrolments` | Programme / registry staff | `request_payload`: `{identifier_type, identifier_value}` → enrolments + benefits |
| Beneficiary Portal API (later) | Residents | Own enrolments and benefits; consent-aware |

These reuse Registry staff / bene portal patterns; they are not substitutes for the Partner DCI APIs.
---

## Error handling

Follow DCI common exception handling and API error code directories:

- CD.COM.API.01 common errors
- CD.COM.API.02 search / on-search
- CD.COM.API.03 subscribe / unsubscribe
- CD.COM.API.04 status / on-status

IBR-specific cases to document at implementation:

| Case | Expected behaviour |
|---|---|
| Unknown programme code | Reject or quarantine with clear error; do not silently invent programme metadata |
| Duplicate benefit id | Idempotent success (no double-count) |
| Subject not found on `/enrolled` | `no` (not an error), unless identifier format invalid |
| Partial batch failure | Per-item errors + overall acknowledgement semantics per DCI |

---

## Versioning

- Align Partner routes with DCI versioning practices used by Registry
- Pin consumed JSON-LD schemas to a tagged `extensions/ibr/v1` revision
- Document OpenG2P profile deviations (if any) in this repo under `docs/` — prefer zero deviations
