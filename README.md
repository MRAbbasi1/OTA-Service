# OTA-Service

[![Python 3.13](docs/media/badges/python.svg)](pyproject.toml) [![API FastAPI](docs/media/badges/api.svg)](app/api/v1) [![PostgreSQL 18](docs/media/badges/db.svg)](docs/BACKGROUND-SCHEMA.md) [![MinIO Private](docs/media/badges/storage.svg)](docs/10-storage.md) [![License MIT](docs/media/badges/license.svg)](LICENSE)

[![Manifest 5 fields](docs/media/badges/manifest.svg)](docs/OTA-CONTRACT.md#manifest) [![HTTP Exact length](docs/media/badges/http.svg)](docs/OTA-CONTRACT.md#firmware-response) [![Policy 3 scopes](docs/media/badges/policy.svg)](docs/07-update-policy.md) [![Tests pytest](docs/media/badges/test.svg)](docs/11-testing-strategy.md)

**OTA-Service decides which firmware a device may install and checks permission again before streaming the binary.** A controller can receive a signed manifest, go offline and return after an operator has paused the rollout. The download endpoint evaluates the current policy before sending any bytes.

[Device contract](docs/OTA-CONTRACT.md) · [Run locally](#run-locally) · [Engineering cases](docs/engineering.md) · [Documentation index](docs/README.md)

[![An administrator publishes a signed release. A device requests a manifest and then a binary. FastAPI checks PostgreSQL and streams the selected object from private MinIO.](docs/media/delivery.svg)](docs/03-architecture.md)

## Follow one update

| Stage | Behavior | Implementation |
| --- | --- | --- |
| Publish | The release producer signs the manifest. The service checks its fields against the uploaded artifact and the canonical delivery URL. Publication is explicit. | [Release service](app/services/firmware.py) · [Manifest validation](app/domain/manifest.py) |
| Poll | A device sends its serial and token. A valid running version on the manifest request updates the device record. | [Authentication](app/services/device_auth.py) · [Routes](app/api/v1/ota.py) |
| Select | Device policy takes precedence over device type, then global policy. Priority breaks ties within a scope. Equal top priorities produce a conflict. | [Resolver](app/domain/policy.py) · [Update decisions](app/services/update_decision.py) |
| Deliver | The API authenticates again, resolves the exact release and checks delivery policy. It returns the signed byte count directly, without a redirect to storage. | [OTA service](app/services/ota.py) · [MinIO adapter](app/storage/minio.py) |
| Observe | A completed transfer records delivery. A later authenticated poll can report the version actually running. | [Communication history](docs/DEVICE-COMMUNICATIONS.md) · [Operational evidence](docs/OPERATIONAL-EVIDENCE.md) |

## Device protocol

```http
GET /api/v1/firmware/{device_type}/{platform}/manifest.json
GET /firmware/{device_type}/{platform}/v{version}/{filename}
```

Send `X-Device-Serial` and `X-Device-Token` on both requests over HTTPS. The optional `X-Device-Mac` carries the raw eFuse value. Report the running numeric version in `X-Device-Firmware-Version` on the poll.

A successful poll returns the stored signed manifest with five fields. The controller verifies it and uses its exact URL. A current device can receive `404` with `X-OTA-Reason: NO_UPDATE`. Check the reason before diagnosing a missing route. See the [response matrix](docs/OTA-CONTRACT.md#status-semantics) and [worked request](docs/DEVICE-INTEGRATION.md).

## Run locally

Use Python 3.13 and uv. In a fresh checkout, the example configuration is sufficient for the following in-memory checks. These exercise policy resolution, manifest validation and device URL limits without starting a server.

```sh
git clone https://github.com/MRAbbasi1/OTA-Service.git
cd OTA-Service
uv sync --all-groups --frozen
cp -n .env.example .env
uv run --frozen pytest -q tests/test_policy_resolver.py tests/test_manifest.py tests/test_update_path.py
```

For a running API, configure a dedicated development database, private MinIO bucket and local secrets first. [Local setup and first administrator](CONTRIBUTING.md#starting-local-services) explains which services the development Compose file provides. The full test suite truncates tables in the configured test database.

## Explore the backend

- **Firmware engineers** can start with [device integration](docs/DEVICE-INTEGRATION.md) and [parser limits](docs/16-update-path-and-publication.md).
- **Backend engineers** can trace [five failure cases](docs/engineering.md), inspect the [database model](docs/BACKGROUND-SCHEMA.md) or review the [administration API](docs/09-api-specification.md).
- **Fleet operators** can review [release and deletion rules](docs/RESOURCE-RULES.md), [deployment](docs/13-deployment.md) and the [operations runbook](docs/18-operations.md).

[All guides and decisions](docs/README.md) · [Contributing](CONTRIBUTING.md) · [Security reporting](SECURITY.md) · [MIT license](LICENSE)
