# OpenG2P Integrated Beneficiary Registry

Cross-programme ledger of enrolments and benefits (DCI IBR).

## Components

| Component | Audience | Purpose |
|---|---|---|
| **partner-api** | PBMS / SP-MIS | `POST /ibr/v1/enrollment/updates`, `POST /ibr/v1/enrolled` |
| **staff-api** | Registry / programme staff | `GET /ibr/v1/beneficiaries/{id}/enrolments` |

Both Deployments use the same `openg2p/openg2p-ibr-api` image with `IBR_API_AUDIENCE` set to `partner` or `staff`.

## Prerequisites

- Commons Postgres (`commons-postgresql`)
- Commons Keycloak (when `keycloak-init.enabled`)
- Istio gateway `internal` (when VirtualServices enabled)
- Optional: Partner Management, IAM staff-portal API

## Install

```bash
helm dependency update deployment/charts/openg2p-ibr
helm upgrade --install ibr deployment/charts/openg2p-ibr \
  -n <namespace> \
  --set global.namespace=<namespace>
```

Registry extensions should point `openg2p-ibr-client` at the **staff-api** Service /
hostname. PBMS publishers should call the **partner-api**.
