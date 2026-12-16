# Open decisions

Resolve open items before large-scale implementation. Record the chosen option and date when decided.

**Start here:** [Decision 0 — Product shape](#0-product-shape-where-ibr-lives) — normative design in [Feature Design Document](02-architecture.md).

---

## 0. Product shape

| Choice | Summary |
|---|---|
| **Interface (I)** | Abstract `IbrInterface` in registry-platform; impls in domain registries and/or dedicated IBR manifestation; interface holds **no** data; Pattern **S** (shared) or **E** (per-registry) by implementation |

**Status:** **Decided — Interface (I)** (2026-12-15).

---

## 1. Deployment topology (Pattern S vs E)

| Option | Pros | Cons |
|---|---|---|
| **S. One shared IBR instance** | True cross-programme view; simple PBMS URL | Extra manifestation; multi-ministry governance |
| **E. IBR embedded per domain registry** | Local ownership / residency | Overlap queries need fan-out; PBMS routing map |
| **H. Hybrid** | Flexible per programme | More ops complexity |

**Status:** Open — **both S and E are valid**. Country/implementation chooses. Default **demo** suggestion: **S**.

---

## 2. Assistance unit primary keys

| Option | Pros | Cons |
|---|---|---|
| **A. Individual UIN + optional household id** | Fits person programmes and NSR links | HH-only programmes need care |
| B. Household-only root | Simple for HH cash | Awkward for individual schemes |
| C. Dual primary registers (Person + Household) | Flexible | More complex Enrolment linking |

**Status:** Open — default lean **A**.

---

## 3. Who may publish in Phase 1?

| Option | Pros | Cons |
|---|---|---|
| **A. OpenG2P PBMS only** | Fastest; controlled mapping | Delays multi-SP-MIS proof |
| B. PBMS + one external stub publisher | Proves Partner write early | Slightly more work |

**Status:** Open — default lean **A**, design auth for **B**.

---

## 4. Benefit grain

| Option | Pros | Cons |
|---|---|---|
| **A. Every disbursement line** | Full history; accurate sums | Higher volume |
| B. Per-cycle summary per beneficiary | Smaller | Less audit detail |
| C. Configurable per programme | Flexible | Harder to reason about |

**Status:** Open — default lean **A** for cash.

---

## 5. What counts as “enrolled” for enrolment check?

| Option | Pros | Cons |
|---|---|---|
| **A. Active + Reinstated** | Matches “currently receiving / eligible to receive” | Confirm country policy |
| B. Any non-terminal status | Broader | May over-block |
| C. Configurable per programme | Flexible | Harder defaults |

**Status:** Open — default lean **A**.

---

## 6. Missing subject on publish

| Option | Pros | Cons |
|---|---|---|
| **A. Create minimal stub** in implementing registry | Publisher never blocked | Stub governance |
| B. Reject until subject exists in SR | Cleaner SR | PBMS/order coupling |
| C. Quarantine queue | Safe | Ops overhead |

**Status:** Open — default lean **A** for dedicated IBR (Pattern S); per-impl policy for Pattern E.

---

## 7. Partner auto-approve vs change request

| Option | Pros | Cons |
|---|---|---|
| **A. Partner publish auto-applies** (no CR per benefit line) | Fits ledger volume | Less staff control |
| B. Full CR workflow per update | Audit UX | Too heavy for disbursements |

**Status:** Open — default lean **A** for benefit lines; CR optional for corrections.

---

## 8. Auth

| Option | Pros | Cons |
|---|---|---|
| **A. Partner Management JWS** (write) + staff OIDC (read) | Aligns with OpenG2P | More wiring |
| B. mTLS only at mesh | Simple | Weaker partner identity |
| C. Deferred (dev open) | Fast Phase 1 | Not production |

**Status:** Open — design for **A**; allow **C** only in local/dev.

---

## 9. Cross-registry `get_enrolments` (Pattern E)

| Option | Pros | Cons |
|---|---|---|
| **A. Home registry only** in v1 | Simple | Incomplete national view |
| B. Fan-out merge gateway | Full picture | Latency / partial failure |
| C. Require Pattern S for national view | Clear | Limits E countries |

**Status:** Open — default lean **A** for v1 panels; document **B** as optional.

---

## Decision log

| Date | Decision | Choice |
|---|---|---|
| 2026-12-15 | Product shape (Decision 0) | **Interface (I)**; Pattern S/E by implementation |
