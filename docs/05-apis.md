# APIs

IBR’s **capability** follows DCI common methods plus IBR-specific operations. Normative definitions live in:

- [DCI IBR API section](https://standards.spdci.org/standards/dci-standards/wip-integrated-beneficiary-registry-v1.0.0/ibr/1.-crvs/api)
- [spdci/standards](https://github.com/spdci/standards)
- [spdci/schemas `extensions/ibr/v1`](https://github.com/spdci/schemas/tree/main/extensions/ibr/v1)

**Product shape: Interface (I).** Operations are defined on `IbrInterface` in registry-platform (see [Feature Design Document](02-architecture.md) §§5–7). HTTP surfaces are exposed by **registry** staff/partner APIs (dedicated IBR manifestation and/or domain registries). The interface holds **no** data.

## Contract first (ports)

Callers (PBMS, registry UI backends) should depend on **operations**, not on a particular host topology.

| Port | Operation | DCI | Typical caller |
|---|---|---|---|
| Write | `publish_updates` | API.IBR.01 / PRS.IBR.02–03 | PBMS |
| Read | `check_enrolled` | API.IBR.02 / PRS.IBR.01 | PBMS eligibility |
| Read | `get_enrolments` | Staff read | FR/NSR/DR staff UI |
| Read (later) | `search` / `subscribe` | API.COM.01–03 | Partners / analytics |

### Conceptual DTOs

- `SubjectRef` — `identifier_type`, `identifier_value`, optional `assistance_unit`  
- `EnrolmentUpdateFact` — subject, programme_code/name, status, dates, `external_enrolment_id`, `source_system`, `benefits[]`  
- `BenefitFact` — type/name/amount/currency/quantity/date, `external_benefit_id`  
- `EnrolledQuery` / `EnrolledResult` — subject + programme_code + `enrolled: bool`  
- `EnrolmentProfile` — subject + enrolments (+ nested benefits)  

Idempotency keys: `external_enrolment_id`, `external_benefit_id`.

## HTTP shape (OpenG2P)

When exposed over HTTP from a registry API, use the G2P envelope (same as registry-platform):

**Request:** `request_header` + `request_body.request_payload`  
**Response:** `response_header` + `response_body.response_payload`

Suggested paths (per IBR-capable registry deployable):

| Path | Method | Maps to |
|---|---|---|
| `/ibr/v1/enrollment/updates` | POST | `publish_updates` |
| `/ibr/v1/enrolled` | POST | `check_enrolled` |
| `/ibr/v1/get_beneficiary_enrolments` | POST | `get_enrolments` |

Exact prefix may follow each API’s existing conventions; keep operation semantics stable.

### API.IBR.01 — Enrolment / updates

**`request_payload`:** `{ "items": [ EnrolmentUpdateFact, ... ] }`  
**`response_payload`:** `{ "accepted", "failed", "errors" }`

### API.IBR.02 — Enrolled

**`request_payload`:** `{ "items": [ EnrolledQuery, ... ] }`  
**`response_payload`:** `{ "results": [ EnrolledResult, ... ] }` — **yes/no only**

### Staff read — get enrolments

**`request_payload`:** `{ "identifier_type", "identifier_value" }`  
**`response_payload`:** `EnrolmentProfile`

## Topology and URLs

| Pattern | Who exposes `/ibr/...` | PBMS target |
|---|---|---|
| **S** (shared) | Dedicated IBR manifestation | One base URL |
| **E** (per-registry) | Each domain registry (FR, NSR, …) | Programme → registry base URL map |
| Hybrid | Mix | Per-programme routing |

## DCI COM (later)

Search / subscribe / notify follow existing Registry Partner DCI patterns. Implementations may reuse Gen2 search/outgestion or provide lean equivalents — still behind the same capability story.

## Auth (target)

| Audience | Target mechanism |
|---|---|
| Partner write / enrolled check | Partner Management JWS (or equivalent) |
| Staff read | Staff OIDC / IAM (registry norms) |

Dev may leave auth off; production design for partner + staff auth separately.

## Error handling

Follow DCI common exception patterns where using DCI envelopes; for G2P envelope use `response_header.response_status` = `SUCCESS` \| `ERROR`.

| Case | Expected behaviour |
|---|---|
| Unknown programme code | Reject or quarantine with clear error |
| Duplicate benefit / enrolment id | Idempotent success |
| Subject not found on enrolled check | `enrolled: false` (unless id format invalid) |
| Partial batch failure | Per-item errors + overall ack semantics |

## Versioning

- Keep operation names and DTO fields stable across Pattern S/E  
- Pin consumed JSON-LD / DCI revisions when Partner DCI search is added  
- Document OpenG2P profile deviations under `docs/` — prefer zero deviations  
