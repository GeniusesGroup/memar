---
Title: "Memory Record"
Labels: Draft
Start Date: 2026-10-23
ID: 497992
---
# Memory Record

## Abstract
A caller needs a stable way to refer to one logical item as its contents change. That reference should keep its meaning when the item's provider or placement changes. Record draws this boundary between logical identity and the changing value associated with it.

## Motivation
A common memory layer serves domains with different value meanings and different reliability needs. If the common Record model chose a domain schema or one persistence strategy, every consumer would inherit choices that belong to its own requirements. Keeping the common model narrow lets each domain select the guarantees it needs while preserving a stable reference to its value.

## Explanation
A caller's reference answers which logical item it means; a provider's placement answers where that item currently lives. Keeping those concerns separate lets identity and storage allocation evolve independently.

The contents belong to the domain that interprets them. Record does not assign application meaning or a schema to those contents. Storage placement and recovery are determined by the services composed for a deployment.

The separation between identity and contents supports relocation without making a storage mechanism part of a caller's reference. It also leaves version history and domain-specific conflict policy to the domains that need those concepts.

## Storage boundary

Record preserves the identity of a logical item as its value and placement change. The domain owns the meaning of the value. The persistence provider maps the value to its storage representation and supplies the guarantees required by the composed service.

The deployment selects the provider and its durability and freshness policy. Record callers use the same operations with local or distributed persistence. Placement, network access and recovery stay with the selected provider. A value spanning several physical frames requires a consistent logical read and publication boundary owned by the persistence realization.

## Protocol
The [Record protocol](protocol/record.kh) and [Record_Value contract](protocol/record-value.kh) declare the shared model. Caller-facing operations are declared independently in the [Get](services/get-record/protocol/get-record.kh), [Add](services/add-record/protocol/add-record.kh), and [Set](services/set-record/protocol/set-record.kh) service folders.

## Changelog
- 2026-12-13: Removed implementation, adapter, test-procedure, and migration-history detail from the module explanation. Current contracts remain in Khayyam; task-specific history remains in Memar task records.
