---
Title: "Memory Store"
Start Date: 2026-10-26
ID: 498060
---
# Memory Store

## Abstract
Store retains byte values under addresses for existing implementations. Its Khayyam protocol, [`protocol/store.kh`](protocol/store.kh), governs those implementations during migration. Store is scheduled for removal after its consumers remove their Store dependencies and retained behavior/data has a verified disposition. New domain contracts use their own semantic identifiers; do not add `Store_Identifier` or `MemoryAddress` solely for backend compatibility.

## Existing implementations
This document records the retirement decision and migration boundary for existing implementations. It does not define Store as a shared persistence layer, a default for new modules, or an extension point for new domain work. Read the Khayyam declarations and their companions for the exact contract that current adapters still realize; do not infer any additional operation or guarantee from this document.

## Migration and retirement
Move each retained behavior to the service and persistence contract owned by the concern that needs it. Preserve required data or record its verified disposition before removing the last implementation. Retire Store only after no consumer depends on its protocol or runtime. This document does not prescribe one replacement contract for every consumer.

## Resource lifetime
An adapter's external resource is acquired and released inside the owning service or composition boundary. Domain callers use the owner's request/response service and do not receive adapter or Graph implementation handles to close. The shared service shape is defined by [Service Contract](../../../process/service/rules/service-contract/service-contract.md#the-rule).
