# OTA-Service documentation

[![Device ESP32-S3](media/badges/device.svg)](DEVICE-INTEGRATION.md) [![API FastAPI](media/badges/api.svg)](../app/api/v1) [![PostgreSQL 18](media/badges/db.svg)](BACKGROUND-SCHEMA.md) [![MinIO Private](media/badges/storage.svg)](10-storage.md)

[Project overview](../README.md) · [Local environment](../CONTRIBUTING.md#starting-local-services) · [Five engineering cases](engineering.md)

## Choose a path

| Goal | Start here | Then verify |
| --- | --- | --- |
| Connect a controller | [Wire contract](OTA-CONTRACT.md) and [integration examples](DEVICE-INTEGRATION.md) | [OTA route tests](../tests/test_ota_api.py) |
| Enroll a device | [Device lifecycle](05-device-management.md) and [administration API](09-api-specification.md) | [Device tests](../tests/test_devices.py) |
| Publish a release | [Firmware management](06-firmware-management.md) and [URL budgets](16-update-path-and-publication.md) | [Firmware validation](../tests/test_firmware_service.py) |
| Explain a missing offer | [Policy precedence](07-update-policy.md) and [application flows](APP-FLOW.md) | [Decision tests](../tests/test_update_decision.py) |
| Investigate a transfer | [Communications](DEVICE-COMMUNICATIONS.md), [evidence](OPERATIONAL-EVIDENCE.md) and [observability](12-observability.md) | [Evidence tests](../tests/test_operational_evidence.py) |
| Archive or remove data | [Resource rules](RESOURCE-RULES.md) and [database lifecycle](BACKGROUND-SCHEMA.md) | [Retention tests](../tests/test_retention.py) |
| Operate a deployment | [Deployment](13-deployment.md), [CI/CD](14-ci-cd.md) and [runbook](18-operations.md) | [Health checks](../tests/test_health.py) |

## Design and requirements

- [Project scope](00-project-overview.md) · [Product requirements](PRD.md) · [Technical requirements](TRD.md) · [Requirements history](01-requirements.md)
- [Domain model](02-domain-model.md) · [Architecture](03-architecture.md) · [Protocol details](04-ota-contract.md) · [Storage](10-storage.md)
- [Security model](08-security.md) · [Verification matrix](17-security-verification.md) · [Reporting a vulnerability](../SECURITY.md)
- [Testing strategy](11-testing-strategy.md) · [Quality gates](QUALITY.md) · [Implementation plan](IMPLEMENTATION-PLAN.md) · [Roadmap](../ROADMAP.md)
- [Decision history](15-implementation-decisions.md) · [Documentation audit](DOCUMENTATION-AUDIT.md)

For device request and response requirements, use the [OTA server contract](OTA-CONTRACT.md). Dated evidence describes the environment at the time of the check. Consult the current [workflow](../.github/workflows/ci-cd.yml) before planning a deployment.

## Architecture decisions

1. [Hardware inventory and the optional eFuse MAC](adr/0001-hardware-silicon-anchor-efuse-mac.md)
2. [Exact-length delivery without redirects](adr/0002-exact-length-streaming-without-redirects.md)
3. [Deterministic policy selection](adr/0003-deterministic-policy-engine.md)
4. [Browser sessions and CSRF](adr/0004-httponly-cookie-session-and-csrf.md)
