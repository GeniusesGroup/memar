---
Title: "Harf Pack: Legacy ASCII Convenience Wrapper"
Labels: Draft
Start Date: 2026-12-09
---
# Harf Pack: Legacy ASCII Convenience Wrapper

## Assigned Script ID
- **4-octet (3-octet Script ID)**: `0xFF 0xFF 0x81` (`0xFF 0xFF 0x81 0x00..0x7F`, 128 slots).

## Why 4 Octets?
This pack exists **solely** as an opt-in, verbatim convenience wrapper for legacy 7-bit `ASCII` bytes (`0x00..0x7F`). Under Harf's `1* 0` framing, all 128 `ASCII` values fit verbatim in the terminating `0xxxxxxx` octet (`Byte 4`), prefixed by the 3-octet script ID `0xFF 0xFF 0x81`.

Placing legacy `ASCII` in the 4-octet tier (4 octets per wrapped byte) is **deliberate**: it makes casual misuse prohibitively expensive and ensures authors use Harf's native `core-math` (1 octet) and `latin` (2 octets) packs instead.

## Mapping
- Every legacy 7-bit `ASCII` byte `b` (`0x00 <= b <= 0x7F`) maps directly to the 4-octet Harf sequence `[0xFF, 0xFF, 0x81, b]`.
