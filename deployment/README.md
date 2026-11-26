# IBR deployment

Helm chart: [`charts/openg2p-ibr`](charts/openg2p-ibr).

## Chart layout

```
charts/openg2p-ibr/
├── Chart.yaml                 # common + postgres-init + keycloak-init
├── values.yaml
├── questions.yaml             # Rancher UI
├── app-readme.md
├── files/iam-registration/
└── templates/
    ├── _helpers.tpl
    ├── partner-api/           # Deployment, Service, HPA, SA, VS, Gateway
    ├── staff-api/             # same
    └── iam-register/          # optional IAM tile job
```

## Local render check

```bash
cd charts/openg2p-ibr
helm dependency update
helm template ibr . --set global.namespace=trial | less
```

## Notes

- Same image for both APIs; audience is selected with `IBR_API_AUDIENCE`.
- Partner auth against Partner Management is wired via `IBR_PARTNER_MGMT_API_URL` but `IBR_PARTNER_AUTH_ENABLED` defaults to `false` until Phase 1 hardening.
- Non-root `runAsUser: 1001` matches the API Dockerfile.
