# Roadmap

Aligned with OpenG2P platform roadmap: **finish DCI IBR work in 2026**.

**Product shape:** IBR as **interface** in registry-platform; implementations in domain registries and/or dedicated IBR manifestation; Pattern **S** or **E** by implementation. See [Feature Design Document](02-architecture.md).

---

## Phase 0 — Spec & product docs _(current)_

**Goal:** Lock the interface design.

- [x] Problem framing vs Social Registry and PBMS  
- [x] DCI process mapping PRS.IBR.01–04  
- [x] Domain model (logical facts)  
- [x] **Decision 0 = Interface (I)**  
- [x] Pattern S / E documented as implementation choices  
- [ ] Stakeholder review (platform, registry, PBMS, country implementers)  
- [ ] Pin DCI schema / OpenAPI commit SHAs  

**Exit:** Agreement on `IbrInterface` operations + S/E topologies.

---

## Phase 1 — Platform contract + one reference impl

**Goal:** `IbrInterface` in registry-platform; at least one working implementation; PBMS can publish; one registry can read.

Deliverables:

- [ ] `IbrInterface` + DTOs in `openg2p_registry_core`  
- [ ] Optional HTTP routes on registry staff/partner API delegating to `get_component()`  
- [ ] Reference impl — prefer **Pattern S** dedicated IBR extension **or** one embedded (e.g. Farmer) **Pattern E**  
- [ ] PBMS publisher worker + routing config (`shared` vs `per_registry`)  
- [ ] Staff panel (or client) calling `get_enrolments`  
- [ ] Idempotent publish + `check_enrolled`  

**Exit:** One PBMS cycle visible via interface; one registry UI can display enrolments.

---

## Phase 2 — Second topology + eligibility

**Goal:** Prove the other pattern and eligibility check.

- [ ] Second reference: if Phase 1 was S, add E (or vice versa)  
- [ ] PBMS `check_enrolled` in eligibility (batch)  
- [ ] Auth hooks (partner write / staff read)  

**Exit:** Same PBMS/UI code works against S or E via config.

---

## Phase 3 — Search, events, multi-publisher

- [ ] DCI search / subscribe as needed  
- [ ] Second publisher (external SP-MIS stub)  
- [ ] Optional Pattern E fan-out merge for national `get_enrolments`  

---

## Phase 4 — Analysis and polish

- [ ] PRS.IBR.04 analysis paths (query SR, do not copy SoR)  
- [ ] Overlap / multi-programme views  
- [ ] Ops runbooks for S vs E  

---

## Explicitly deferred

| Item | Notes |
|---|---|
| Mandatory standalone `ibr_db` product | Storage is impl (S or E); not required by the interface |
| Ad-hoc benefit tags without `IbrInterface` | Rejected |
| Full intake/CR per benefit line | Discouraged; prefer partner auto-apply |
