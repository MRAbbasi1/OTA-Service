# Five decisions behind a firmware download

[![Policy 3 scopes](media/badges/policy.svg)](07-update-policy.md) [![HTTP Exact length](media/badges/http.svg)](OTA-CONTRACT.md#firmware-response) [![Tests pytest](media/badges/test.svg)](11-testing-strategy.md)

[Overview](../README.md) · [Guide index](README.md) · [Wire contract](OTA-CONTRACT.md)

## A rollout stops between requests

A device polls while release 2.1.0 is available. Before the device fetches the binary, an operator activates a device-level disable policy. The URL remains valid as a reference to the release. The download handler evaluates the current policy and withholds the bytes with a no-offer response.

Deprecation has different semantics. It removes a release from new offers while permitting an otherwise eligible in-flight download. An explicit block is the relevant control for stopping delivery.

[Delivery decision](../app/services/update_decision.py) · [Download endpoint tests](../tests/test_ota_api.py) · [Policy tests](../tests/test_update_decision.py)

## Two policies disagree

Suppose a global rule has priority 100 and a device-specific pin has priority 1. The device pin wins because the resolver selects scope first. A second active device rule with the same winning priority creates a conflict. The service fails closed. A policy becomes effective at its start time and expires at its end time.

[Pure resolver](../app/domain/policy.py) · [Boundary tests](../tests/test_policy_resolver.py) · [Policy guide](07-update-policy.md)

## A device reports the same version it was offered

An offer records a decision. The stream completion callback records a transfer. Neither observation proves a successful boot. A later manifest request carrying the new version provides a separate device report. Check the source and time of the recorded version before interpreting a fleet chart.

[Transfer callback](../app/services/ota.py) · [Evidence model](OPERATIONAL-EVIDENCE.md) · [Communications tests](../tests/test_communications.py)

## A release fits storage but exceeds the client URL buffer

The complete absolute URL must fit within 95 characters. A longer hostname can invalidate an otherwise valid combination of product code, platform, version and filename. Derive the final URL before signing. Changing the hostname after signing changes a signed field.

[Path builder](../app/domain/update_path.py) · [Length tests](../tests/test_update_path.py) · [Publication guide](16-update-path-and-publication.md)

## An operator removes an archived release

A previously published version retains its reservation for that device type and platform. The cleanup path removes the objects and their stored versions while preserving the version text on existing OTA attempts. A historical entry can therefore outlive the release it describes.

[Resource rules](RESOURCE-RULES.md) · [Release service](../app/services/firmware.py) · [Firmware API tests](../tests/test_firmware_api.py)
