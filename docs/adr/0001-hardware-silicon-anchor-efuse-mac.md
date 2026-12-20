# 1. Hardware Silicon Anchor via Factory eFuse MAC

Date: 2026-10-17

## Status

Accepted for inventory. The [current contract](../OTA-CONTRACT.md) supersedes the original mandatory-header rule.

## Context

Connected IoT devices frequently use external Ethernet controllers (such as W5500) or Wi-Fi PHY modules where the network MAC address is either software-configurable, ephemeral, or dynamically assigned by the physical network interface. In security models that rely on network MAC addresses for device identification:
1. MAC address spoofing allows unauthorized hardware to pose as legitimate enrolled devices.
2. Swapping a peripheral PHY board changes the device's apparent identity, breaking device management tracking.

## Decision

Store the raw factory eFuse MAC as optional inventory data, normalized to uppercase colon-separated hexadecimal when supplied at enrollment. Keep the Ethernet interface address separate. A device may send the eFuse value in `X-Device-Mac`.

## Consequences

Replacing a network interface does not change the silicon identifier. The [OTA authenticator](../../app/services/device_auth.py) requires the serial and active token on both requests. Missing or mismatched MAC metadata does not reject an otherwise valid request. Operators investigating a forbidden response should check the serial and lifecycle state.
