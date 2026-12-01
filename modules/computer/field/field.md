---
Title: "Field Domain"
---
# Field Domain

## Abstract
The Field domain owns two collection views that group Variable Types and runtime references by Capsule membership. It has no singular `Field` value abstraction: membership is a relation between a Capsule schema and a Variable Type, while runtime reference identity belongs to Memory/Reference or the runtime.

## Two collection views
- `Declared_Fields` is the definition-time membership view over Variable Type identities listed by a Capsule Type.
- `Fields` is the runtime membership view over the runtime references associated with those declared members of a Capsule instance. It does not introduce a Variable runtime object or own reference identity.

Both compose `Container_Iterate` and inherit its traversal contract without adding a Field-specific iterator or visitor; the method's signature is declared in [Container Iterate](../adt/container/protocol/iterate.kh). A realization may use its concrete member Type in its implementation while keeping this shared traversal contract; no type-specific iterator abstraction is needed for either view. This follows [Type → Categories of Type](../type/type.md#categories-of-type). `Container_ElementIndex` identifies a position during a traversal only. It is not a Field, slot, declaration, or runtime Variable identifier.

Each Variable Type has its own `Type_Identifier`; its parent/value contract has a different `Type_Identifier`. Consequently, `left` and `right` can be distinct Variable Types that both inherit `URI`, and consumers must not treat the parent Type identifier as a unique key for Fields. Runtime reference or instance identities, if needed, are owned by their runtime domains and remain distinct from both Type identifiers.

## Type-owned structure
The Field domain defines membership and traversal views; it does not define a universal shape, occurrence count, optionality, or mutual-exclusion policy for their contents. The Capsule Type that owns a schema determines which Variable Types it contains and the rules those members follow. A collection-valued Type and multiple independently identified Variable Types are distinct representations, and the owning Type chooses between them according to its own data and lifecycle.

## Ownership boundaries

| Concern | Owner |
| --- | --- |
| Variable Type identity and parent Type | Variable / Type |
| Membership of Variable Types and runtime references in Capsule-owned views | Field domain, exposed by Capsule abstractions |
| Runtime instance, binding, and reference identities | Runtime and Memory/Reference |
| Referent lookup, reference replacement, and binding | Memory/Reference and the owning policy |
| Member access and Capsule schema authority | Capsule Type and its access policy |
| Structure and constraints of a Type's own data | The owning Type and its domain |
| Encoded bytes and value representation | The value Type and its codec |

## Khayyam
Khayyam states the source-level realization of Variable Types. Its `tp … vr { Parent }` syntax and Capsule membership references are documented in [Khayyam → Variable Type (`vr`)](../khayyam/khayyam.md#variable-type-vr). This domain does not define grammar, parsing, compiler behavior, or editor behavior.
