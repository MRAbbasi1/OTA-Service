# OTA Server Contract

[![Manifest 5 fields](media/badges/manifest.svg)](OTA-CONTRACT.md#manifest) [![HTTP Exact length](media/badges/http.svg)](OTA-CONTRACT.md#firmware-response)

This document summarizes the authoritative backend obligations for device-facing OTA delivery to connected microcontrollers (ESP32-S3). Backend developers, firmware reviewers, operators, and test authors read it before changing OTA routes or delivery infrastructure. This document does not govern administrative UI behavior.

## Scope

- In scope: request headers, manifest and firmware responses, authentication semantics, signature binding, and transport constraints.
- Out of scope: release-management UI, policy authoring UX, and firmware source implementation.

## Required requests

```text
GET /api/v1/firmware/{device_type}/{platform}/manifest.json
GET /firmware/{device_type}/{platform}/v{version}/{filename}
```

Authentication is anchored on `X-Device-Serial` and `X-Device-Token`. `X-Device-Mac` is optional; it represents the raw eFuse value. A missing or mismatched MAC does not cause authentication failure. On manifest polls, a valid `X-Device-Firmware-Version` (for example `2.6.3`) is recorded as `device_reported`. See [authentication](../app/services/device_auth.py) and [poll handling](../app/services/ota.py).

## Manifest

The successful response is JSON with exactly `version`, `url`, `md5`, `size`, and `signature`. The signed payload is exactly `<version>|<url>|<md5>|<size>`. The device requires a non-empty signature and accepts only a strictly newer numeric version.

## Firmware response

- `Content-Type` is `application/octet-stream`.
- `Content-Length` equals the signed manifest size and the emitted byte count.
- No response redirects to object storage or another URL.
- Chunked transfer encoding is not supported.

## Status semantics

| Status      | Meaning to the device                                                               |
| ----------- | ----------------------------------------------------------------------------------- |
| `200`       | Continue parsing or downloading                                                     |
| `401`       | Invalid token; three consecutive failures trigger a 24-hour automatic-check lockout |
| `403`       | Definitive forbidden state; immediate 24-hour automatic-check lockout               |
| `404` (`NO_UPDATE`) | Firmware is up to date (`OtaCheckResult::UP_TO_DATE`); retries cleared, no error shown |
| Other `4xx` | Permanent for the current poll; no retry                                            |
| `429`       | Rate limited; no retry during the current poll                                      |
| `5xx`       | Transient failure; retry with backoff                                               |

For a current device, a typical response is `404` with `X-OTA-Reason: NO_UPDATE` and body `{"code": "no_offer", "reason": "NO_UPDATE"}`. Other no-offer reasons include `NO_ELIGIBLE_RELEASE` and `POLICY_BLOCKED`. Inspect the reason before inferring version state. Because the device treats non-authentication `4xx` as non-retryable, temporary infrastructure failures must use `5xx`.

## Trace the protocol

[Route handlers](../app/api/v1/ota.py) · [Contract tests](../tests/test_ota_api.py) · [Integration examples](DEVICE-INTEGRATION.md) · [Documentation index](README.md)
