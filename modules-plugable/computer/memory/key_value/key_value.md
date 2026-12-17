---
Title: "Key-Value"
Labels: Draft
Start Date: 2026-10-24
ID: 498037
---
# Key-Value

## Abstract
Key-Value presents a byte-keyed current view. Shared data concepts are declared in Khayyam under `protocol/`; caller-facing actions have independent Request/Response contracts under `services/<action>/protocol/`.

Accepted Request outcomes owned by `modules/process/request` can rebuild the current view. Synchronization belongs to `modules/process/sync`. Key identity is exact byte equality, and listing uses unsigned bytewise lexicographic order. Set creates an association or replaces its identifier. Delete succeeds when the key is absent. Each key associates with a `Structured_Value_Identifier`; the referenced content belongs to Structured_Value.

List_Keys selects whole keys through a regular language over octets and uses cursor pagination. Each call observes its own current view. The Khayyam values in `config/` describe optional composed bounds and declare no numeric defaults.
