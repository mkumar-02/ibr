# IBR Interface

## IBR Interface — Feature Design Document

**Project:** OpenG2P Registry Gen2  
**Feature:** Integrated Beneficiary Registry (IBR) Interface  
**Status:** Design  
**Date:** 2026-12-15

***

### 1. Overview

IBR (Integrated Beneficiary Registry) is a **cross-programme capability** for enrolment and benefit facts — who is enrolled where, and what benefits they have received — aligned with [DCI IBR](https://standards.spdci.org/standards/dci-standards/wip-integrated-beneficiary-registry-v1.0.0).

In OpenG2P, IBR is defined first as an **interface** in **registry-platform**. Domain registries (Farmer, NSR, Disability, Worker, …) and/or a dedicated IBR manifestation **implement** that interface and own storage.

The abstract layer **holds no data**. Persistence topology is an implementation choice:

1. **Pattern S (Shared)** — one dedicated IBR instance implements the interface; domain SRs read it
2. **Pattern E (Embedded)** — each domain registry implements the interface and stores facts locally
3. **Hybrid** — mix per programme / ministry

Callers (PBMS, staff UI) depend only on IBR **operations**, not on where rows are stored.

***

### 2. Design Principles

* **Interface-first**: Contract (`IbrInterface` + DTOs) lives in platform core; storage is pluggable
* **No data in the abstract layer**: Platform does not own an `ibr_db`; implementations persist
* **Extensible**: Domain extensions provide `IbrService` via `REGISTRY_EXTENSION_MODULE` (same discovery model as ID generator)
* **Partner-write / staff-read**: PBMS publishes and checks; registry staff mostly read
* **Topology-agnostic callers**: Pattern S vs E is config + which deployable implements the port
* **Idempotent writes**: `external_enrolment_id` / `external_benefit_id` prevent duplicates
* **Minimal PII**: Enough to join subjects; not a second social registry

***

### 3. Scope and Constraints

* **In scope**: `publish_updates`, `check_enrolled`, `get_enrolments`; optional later search/subscribe
* **Not in scope**: Programme rules / disbursement execution (PBMS); socio-economic SoR (domain SRs); payment FA mapping (SPAR)
* **One impl per process**: A registry pod loads one extension via `REGISTRY_EXTENSION_MODULE`
* **Cross-instance behaviour**: HTTP routing (PBMS / gateway), not multiple in-process impls
* **DCI alignment**: Operations map to PRS.IBR.01–03; COM search/subscribe deferred

***

### 4. Data Model

The platform interface does **not** define ORM tables. Implementations store equivalent logical facts. Recommended logical model (portable across Pattern S and E):

```
Programme (catalogue)                    Group (optional)
        │                                         │
        └────────── Enrolment ◀───────────────────┤
                        │                    Beneficiary / subject link
                        │
                        └── Benefit
```

| Logical entity | Role |
|---|---|
| Subject link | Join key (`foundational_id` / UIN, optional household id) |
| Programme | Catalogue entry (`programme_code` = PBMS mnemonic) |
| Enrolment | Subject ↔ programme + status + dates + `external_enrolment_id` |
| Benefit | Discrete receipt under enrolment + `external_benefit_id` |

**Pattern S:** tables/registers live in the dedicated IBR manifestation.  
**Pattern E:** tables/sections live inside the domain registry that implements `IbrInterface`.  
Exact Register vs Table / CR behaviour is per implementation; prefer partner auto-apply for benefit volume.

Related detail: [Domain model](03-domain-model.md).

***

### 5. Interface and Factory

#### 5.1 DTOs

```python
from datetime import datetime
from decimal import Decimal
from typing import List, Optional

from pydantic import BaseModel, Field


class SubjectRef(BaseModel):
    identifier_type: str = "UIN"
    identifier_value: str
    assistance_unit: Optional[str] = None  # person | family | household


class BenefitFact(BaseModel):
    benefit_type: Optional[str] = None
    benefit_name: Optional[str] = None
    benefit_amount: Optional[Decimal] = None
    currency: Optional[str] = None
    benefit_quantity: Optional[int] = None
    benefit_date: Optional[datetime] = None
    external_benefit_id: Optional[str] = None


class EnrolmentUpdateFact(BaseModel):
    subject: SubjectRef
    programme_code: str
    programme_name: Optional[str] = None
    enrolment_status: str = "active"
    enrolment_date: Optional[datetime] = None
    status_change_date: Optional[datetime] = None
    source_system: Optional[str] = None
    external_enrolment_id: Optional[str] = None
    benefits: List[BenefitFact] = Field(default_factory=list)


class PublishAck(BaseModel):
    accepted: int
    failed: int
    errors: List[str] = Field(default_factory=list)


class EnrolledQuery(BaseModel):
    subject: SubjectRef
    programme_code: str


class EnrolledResult(BaseModel):
    subject: SubjectRef
    programme_code: str
    enrolled: bool


class EnrolmentProfile(BaseModel):
    subject: SubjectRef
    display_name: Optional[str] = None
    enrolments: List[dict] = Field(default_factory=list)  # programme + status + benefits
```

#### 5.2 `IbrInterface`

**Location (proposed):** `registry-platform/core/openg2p-registry-core/.../interfaces/ibr_interface.py`

```python
from abc import ABC, abstractmethod
from typing import List


class IbrInterface(ABC):

    @abstractmethod
    async def publish_updates(self, items: List[EnrolmentUpdateFact]) -> PublishAck:
        """Persist enrolment / benefit / status facts (PRS.IBR.02 / .03). Idempotent on external ids."""
        ...

    @abstractmethod
    async def check_enrolled(self, items: List[EnrolledQuery]) -> List[EnrolledResult]:
        """Return yes/no only for subject + programme (PRS.IBR.01)."""
        ...

    @abstractmethod
    async def get_enrolments(self, subject: SubjectRef) -> EnrolmentProfile:
        """Return programmes and benefits for a subject (staff / registry UI)."""
        ...
```

#### 5.3 `IbrFactory`

**Location (proposed):** `registry-platform/core/openg2p-registry-core/.../interfaces/ibr_factory.py`

Same discovery pattern as `G2PIdGeneratorFactory`:

```python
import importlib
import logging

from openg2p_fastapi_common.service import BaseService

from .ibr_interface import IbrInterface

_logger = logging.getLogger(__name__)


class IbrFactory(BaseService):

    def get_ibr(self) -> IbrInterface | None:
        """
        Dynamically load the IBR implementation from the active extension.

        Looks for:
          openg2p_registry_extensions.ibr.ibr_service.IbrService
        """
        try:
            module = importlib.import_module("openg2p_registry_extensions.ibr.ibr_service")
            implementation_class = getattr(module, "IbrService")
            service = implementation_class.get_component()
            if not service:
                service = implementation_class()
            return service
        except (AttributeError, ModuleNotFoundError) as e:
            _logger.warning("No IBR implementation found: %s", e)
            return None
```

Platform staff/partner controllers resolve the port via `IbrFactory.get_component().get_ibr()` (or `IbrService.get_component()` when the concrete class is registered at boot).

***

### 6. Deployment Patterns

#### 6.1 Pattern S — Shared IBR

```
Farmer · NSR · Worker · Disability
        │
        │  get_enrolments (HTTP client)
        ▼
┌───────────────────┐
│ Dedicated IBR     │  implements IbrInterface; owns ledger store
│ manifestation     │
└─────────▲─────────┘
          │ publish_updates / check_enrolled
┌─────────┴─────────┐
│       PBMS        │  single ibr.base_url
└───────────────────┘
```

#### 6.2 Pattern E — Embedded per registry

```
┌────────────────┐  ┌────────────────┐  ┌────────────────┐
│ Farmer IbrService│ │ NSR IbrService │ │ Worker IbrService│
└────────▲───────┘  └────────▲───────┘  └────────▲───────┘
         │                   │                   │
         └───────────────────┼───────────────────┘
                             │ programme → registry URL
                     ┌───────┴───────┐
                     │     PBMS      │
                     └───────────────┘
```

#### 6.3 Hybrid

Per-programme routing: some programmes → shared IBR; others → domain registry IBR. Contract unchanged.

***

### 7. HTTP API Surface

When exposed from a registry staff/partner API, use the G2P envelope (`request_header` / `request_body` → `response_header` / `response_body`).

| Path | Method | Maps to |
|---|---|---|
| `/ibr/v1/enrollment/updates` | POST | `publish_updates` |
| `/ibr/v1/enrolled` | POST | `check_enrolled` |
| `/ibr/v1/get_beneficiary_enrolments` | POST | `get_enrolments` |

Controllers only delegate:

```python
async def enrollment_updates(self, body: EnrolmentUpdatesRequest) -> EnrolmentUpdatesResponse:
    ibr = IbrFactory.get_component().get_ibr()
    payload = body.request_body.request_payload
    result = await ibr.publish_updates(payload.items)
    return construct_success_response(body, result)
```

Auth (target): Partner Management JWS for write/`enrolled`; staff OIDC for read. See [APIs](05-apis.md).

***

### 8. Callers: PBMS

PBMS is the primary **publisher**. Prefer Celery workers (Bridge-like), not synchronous Odoo UI calls.

| Event | Operation |
|---|---|
| Enrolment approved | `publish_updates` (status) |
| Disbursement batch complete | `publish_updates` (benefits) |
| Exit / suspend / reinstate | `publish_updates` (status) |
| Eligibility needs other-programme membership | `check_enrolled` (batch) |

**Routing config:**

| Mode | Setting |
|---|---|
| Pattern S | Single `IBR_BASE_URL` |
| Pattern E | Map `programme_code` / `target_registry` → registry base URL |

**Correlation ids:** `programme_code` ← `program_mnemonic`; `external_enrolment_id`; `external_benefit_id`; subject ← `foundational_id` / UIN via registry adapters.

Repos: [openg2p/pbms](https://github.com/openg2p/pbms) (publisher) · [openg2p/pbms-connectors](https://github.com/openg2p/pbms-connectors) (identity mapping only).

***

### 9. Callers: Registry Staff UI

| Pattern | How panel loads data |
|---|---|
| **E** | In-process `IbrFactory.get_ibr().get_enrolments(subject)` |
| **S** | HTTP/client to shared IBR `get_enrolments` |

Join key: subject `foundational_id` / UIN. On failure: empty / unavailable — do not break core registry flows.

***

### 10. Extension Implementation

#### Directory structure (domain registry)

```
<extension>/src/openg2p_registry_<domain>_extension/
├── app.py                          # IbrService() in Initializer
└── ibr/
    ├── __init__.py
    └── ibr_service.py              # class IbrService(BaseService, IbrInterface)
```

#### Example: Farmer Extension (Pattern E)

```python
from openg2p_fastapi_common.service import BaseService
from openg2p_registry_core.interfaces.ibr_interface import (
    EnrolledQuery,
    EnrolledResult,
    EnrolmentProfile,
    EnrolmentUpdateFact,
    IbrInterface,
    PublishAck,
    SubjectRef,
)


class IbrService(BaseService, IbrInterface):
    """Farmer Registry IBR implementation — stores facts in this registry."""

    async def publish_updates(self, items: list[EnrolmentUpdateFact]) -> PublishAck:
        # upsert enrolments/benefits keyed by external_* ids
        ...

    async def check_enrolled(self, items: list[EnrolledQuery]) -> list[EnrolledResult]:
        ...

    async def get_enrolments(self, subject: SubjectRef) -> EnrolmentProfile:
        ...
```

```python
# app.py — Initializer.initialize()
IbrService()
```

#### Dedicated IBR manifestation (Pattern S)

Same `IbrService` class path under an `ibr-extension` (or equivalent) whose primary job is IBR storage. Domain registries then use an HTTP client for staff panels instead of a local impl.

***

### 11. End-to-End Data Flow

**Publish (Pattern S):**

```
PBMS worker
  → POST {shared-ibr}/ibr/v1/enrollment/updates
    → IbrFactory.get_ibr()  # dedicated IBR extension
      → persist enrolments/benefits
        → PublishAck
```

**Publish (Pattern E):**

```
PBMS worker
  → resolve programme_code → farmer base URL
  → POST {farmer}/ibr/v1/enrollment/updates
    → Farmer IbrService.publish_updates
      → persist in farmer DB
```

**Staff panel (Pattern E):**

```
Staff UI → staff-api → IbrFactory.get_ibr().get_enrolments(UIN)
                     → Farmer IbrService → local store
```

**Enrolment check:**

```
PBMS eligibility → check_enrolled(batch)
  → shared IBR (S) or owning registry (E)
  → enrolled: true|false only
```

***

### 12. Error Handling and Idempotency

| Case | Expected behaviour |
|---|---|
| Duplicate `external_benefit_id` / `external_enrolment_id` | Idempotent success |
| Unknown programme code | Reject or quarantine with clear error |
| Subject not found on `check_enrolled` | `enrolled: false` (unless id format invalid) |
| Partial batch failure | Per-item errors + overall ack |
| IBR unavailable during staff read | Empty / unavailable panel; registry core still works |

***

### 13. Summary

The IBR feature implements a **platform interface** that:

1. **Defines operations** — publish, enrolled-check, get-enrolments (DCI-aligned)
2. **Holds no data** — persistence is always in an implementing registry
3. **Extends via factory** — same `REGISTRY_EXTENSION_MODULE` discovery as Functional ID Generation
4. **Supports Pattern S or E** — shared instance, embedded per registry, or hybrid
5. **Keeps callers stable** — PBMS and UI depend on operations + routing config only

This enables countries to run a national cross-programme ledger **or** sector-local IBR stores without forking the PBMS/UI contract.

***

### 14. Configuration Checklist

| Setting | Location | Example | Notes |
|---|---|---|---|
| `REGISTRY_EXTENSION_MODULE` | registry API/celery env | `openg2p_registry_farmer_extension` | Selects which `IbrService` loads |
| `IBR_BASE_URL` | PBMS workers (Pattern S) | `https://ibr-partner-api...` | Single shared target |
| Programme → registry URL map | PBMS workers (Pattern E) | `FARMER_CASH → https://farmer-...` | Routing table |
| `IBR_ENROLLED_STATUSES` | implementing service | `active,reinstated` | What counts as “yes” |
| Partner / staff auth | registry API | PM JWS / OIDC | Production |

***

### 15. Related docs

| Doc | Content |
|---|---|
| [Overview](01-overview.md) | Problem / positioning |
| [Domain model](03-domain-model.md) | Logical entities in detail |
| [DCI processes](04-dci-processes.md) | PRS.IBR.01–04 |
| [APIs](05-apis.md) | Envelope + path details |
| [Integration](06-integration.md) | PBMS + registry wiring |
| [Roadmap](07-roadmap.md) | Phases |
| [Open decisions](08-open-decisions.md) | Remaining choices |
