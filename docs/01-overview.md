# Overview

## The problem

OpenG2P’s product stack today covers the **front** and **middle** of the social protection delivery chain well:

| Product | What it holds | What it answers |
|---|---|---|
| Social Registries (NSR, Farmer, Disability, Worker, …) | People and households who are *potentially eligible* | Who might receive benefits? |
| PBMS | Programme rules, enrolment lists, entitlements, disbursements | How does *this* programme run? |

What is missing is a **stable cross-programme capability** for actual beneficiaries and benefits:

- How much has this person (or household) received, across programmes?
- How many programmes are they enrolled in, and in what status?
- Are there unintended overlaps that affect eligibility for a new scheme?
- What is coverage by programme, benefit type, and target group?

Without IBR, that picture is reconstructed manually from siloed PBMS / SP-MIS instances — or not at all.

## What IBR is

Per DCI, an **Integrated Beneficiary Registry** consolidates data on benefits received across programmes:

> The goal of an IBR is to provide a comprehensive picture of who is receiving which benefit from which programme.

In OpenG2P, **IBR is defined first as an interface** (capability contract) in **registry-platform**. Concrete registries **implement** that interface and own storage. The abstract layer **holds no data**.

IBR remains both:

- **Operational** — eligibility checks against other programmes, coordination, overlap detection  
- **Analytical** — coverage monitoring, policy planning, accountability

## What IBR is not

| Not this | Why |
|---|---|
| A mandatory standalone database product | Storage is an implementation choice (shared IBR instance and/or embedded in FR/NSR/…) |
| A Social Registry | SR holds *potential* beneficiaries; IBR facts are *received* benefits / enrolments |
| A replacement for PBMS | PBMS remains SoR for programme rules, cycles, and disbursement execution |
| A dump of all SR attributes | Minimise personal data; analysis pulls SR attributes on demand (PRS.IBR.04) |

## Objectives (from DCI, mapped to OpenG2P)

1. Monitor and evaluate coverage across programmes, groups, and regions
2. Prevent and identify unintended enrolment overlaps
3. Support eligibility verification when enrolment in another programme is a criterion
4. Facilitate coordination and transitions across programmes
5. Inform policy, programme adjustments, and strategic planning
6. Improve transparency and accountability of social protection resources

## Product positioning in OpenG2P

```
 Social Registries              PBMS (SP-MIS)           IBR capability
 (potential eligible)           (programme ops)     (interface + impls)
 ───────────────────            ───────────────     ──────────────────
 NSR / Farmer / DR /      ───▶  eligibility        ◀── check_enrolled
 Worker / …                     entitlement
                                disbursement       ───▶ publish_updates
                                                     │
                              staff panels ◀─────────┘ get_enrolments
                              (via same interface)
```

**Product shape: Interface (I)** — see [Feature Design Document](02-architecture.md) (same style as [Functional ID Generation](https://docs.openg2p.org/products/registry/registry/design/functional-id-generation)).

- Platform: `IbrInterface` + `IbrFactory` (no data)  
- Impl: domain registries and/or dedicated IBR manifestation  
- Topology: **Pattern S** (one shared IBR) or **Pattern E** (per-registry IBR) — by implementation

Operating model: **partners (PBMS) write; staff mostly read.**

## In scope (design docs)

- Interface contract and deployment patterns (S / E)  
- Domain model for facts implementations may store  
- DCI process mapping (PRS.IBR.01–04)  
- Integration with PBMS and domain registries  
- Open decisions and roadmap

## Out of scope (for now)

Final auth production hardening details  

- Full DCI search/subscribe productization  
- Mandating a single OpenG2P-hosted `ibr_db`

## Spec authority

Normative external specs: DCI IBR v1.0.0 (WIP) and related schemas. OpenG2P docs here describe how we expose that capability as a **platform interface** with pluggable registry implementations.
