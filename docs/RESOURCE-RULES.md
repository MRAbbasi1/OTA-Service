# Resource Rules

This document defines allowed administrative operations and data-safety rules. Product owners, API developers, dashboard developers, and reviewers use it when designing a mutation. It governs lifecycle, mutability, deletion, authorization, and audit requirements; field-level schemas remain in code and `BACKGROUND-SCHEMA.md`.

## Scope

- In scope: device types, devices, tokens, releases, policies, administrators, attempts, and audit events.
- Out of scope: HTTP presentation and visual layout.

## Operation matrix

| Resource         | Create                      | Editable fields                                                                              | Lifecycle operations                                     | Removal rule                                                                               |
| ---------------- | --------------------------- | -------------------------------------------------------------------------------------------- | -------------------------------------------------------- | ------------------------------------------------------------------------------------------ |
| Device type | Yes | Name, description, hardware revision, and unreferenced path fields | Activate, deactivate | Delete when no device, release, or policy references the type. |
| Device | Yes | Identity through audited safety checks, operational metadata separately | Activate, disable, retire, restore, control OTA access | Permanently delete a provisioned, disabled, or retired device and its tokens. The confirmed related-record option also removes its device-specific policies, linked exchanges, and OTA attempts. |
| Device token | Issue | None | Rotate, revoke | Deleted with the owning device. |
| Firmware release | Binary and signed manifest | Display name and release notes | Validate, draft, publish, deprecate, archive, restore to draft | Permanently delete an archived release and its binary, manifest, and object versions. OTA attempts retain the recorded version. Reserve any formerly published version at that type and platform. |
| Update policy | Yes | Name, description, bounds, priority, window before archival | Activate, deactivate, archive, restore to inactive | Permanently delete an archived policy. |
| Administrator | Yes | Role, active status, own password | Activate, deactivate | Permanently delete a disabled account. The last active super administrator remains protected. |
| OTA attempt, device exchange, audit event | Service-created | None | None | Explicit, audited cleanup before a UTC cutoff. Device exchanges must have completed. |

## History cleanup

The `logs:purge` capability allows a super administrator to remove up to 5,000
matching database records per request. Audit events and OTA attempts use their
creation timestamp, while device exchanges use completion time. Device and
release scope is available where supported. Each operation records its scope,
cutoff, and deleted count in a new audit event. Evidence remains retained by
default. Host logs, process-local service events, and backup copies have their
own lifecycle. See [device communications](DEVICE-COMMUNICATIONS.md).

## Human-facing references

- API payloads may use numeric foreign keys, but dashboards never require an operator to type one.
- Device types are selected by name with code and platform context.
- Devices are selected by serial with type context.
- Releases are selected by version with device-type context.
- Stored IDs remain visible only where required for support or audit correlation.

## Safety rules

- Every mutation requires a named capability and an audit event.
- High-impact actions require confirmation containing the target and effect.
- Collection and detail responses expose server-evaluated eligibility for guarded identity and permanent-deletion actions. Clients show the prerequisite for an authorized deletion. Mutation endpoints repeat checks against the current server state.
- Require a dedicated capability for each purge. Device purge with related records also requires log and policy purge capabilities. Type deletion requires removing all catalog references first.
- Firmware deletion stays in progress if object storage fails. Retry the same archived release to finish. Restoration and publication are blocked once deletion begins.
- Archiving a policy disables it and retains its definition. Restoration leaves it inactive for review.
- A token is issued once, displayed once, hashed at rest, and changed only by rotation.
- Network MAC is not an OTA authentication field and is not part of the standard enrollment workflow.
- A signed manifest is required by the target upload workflow.

## Open Questions

None.
