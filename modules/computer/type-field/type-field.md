---
Title: "Type Field"
---
# Type Field

## Abstract

Type Field owns two collection views that group Variable Types at different times. Declared_Fields groups Variable Type definitions in a schema. Fields groups runtime values whose Types are those Variable Types. There is no standalone Field member identity.

## Collection contracts

[Declared_Fields](protocol/declared-fields.kh) and [Fields](protocol/fields.kh) both inherit [Container_Iterate](../adt/container/protocol/iterate.kh). Their traversal contract is shared; the concrete realization chooses the element representation. Container_ElementIndex is an iteration position and does not identify a member.

The definition-time collection and the runtime collection are distinct. A Variable Type keeps its Type_Identifier when it is declared in a schema. A runtime value is an instance with its own value identity. Collection membership does not make those identities equal or introduce another Field or reference identity.

## Ownership

The schema or value-owning Type decides which Variable Types belong to its declared collection and which runtime values it exposes through Fields. Capsule exposes its declared member collection; Graph edges and File_Metadata may own runtime Fields collections for their respective operations. Memory/Reference owns indirection and reference identity where a realization needs them.
