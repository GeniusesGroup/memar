---
Title: "Field Domain"
---
# Field Domain

## Abstract

The Field domain owns schema policies and the collections through which Variable declarations and runtime Variables are grouped. It has no singular `Field` value abstraction: the reviewed model found no independent Field identity or lifecycle beyond the Variable identities and their owning collections.

## Two collection views

- `Declared_Fields` is the definition-time membership view over `Variable_Declaration` elements owned by a Capsule Type.
- `Fields` is the runtime membership view over `Variable` elements owned by a Capsule instance.

Both compose `Container_Iterate` and inherit its traversal contract without adding a Field-specific iterator or visitor; the method's signature is declared in [Container Iterate](../adt/container/protocol/iterate.kh). The distinction between contract types and realization-specific concrete types follows [Type → Abstraction Contract and Realization Types](../type/rules/abstraction-contract-types/abstraction-contract-types.md). `Container_ElementIndex` identifies a position during a traversal only. It is not a Field, slot, declaration, or runtime Variable identifier.

The identity of a declaration remains its declaration `Type_Identifier`; the declared value Type has a different `Type_Identifier`; a runtime Variable has its own `Variable_Identifier`. Consequently, two member declarations may declare values of the same Type and two runtime Variables may have the same declaration Type identity. Consumers must not treat a payload Type identifier as a unique key for Fields.

## Schema policies

`Field_Cardinality` and `Field_Exclusion` are schema policies owned by this domain and composed by `Variable_Declaration`. Optionality is the `Field_Cardinality_Optional` range (zero or one); a separate `Field_Optional` marker would repeat the same presence fact. Capsule Type membership and access remain responsibilities of the Capsule Type and its access policy; the Field domain does not detach Capsule members from their owning Type.

`Field_Cardinality` constrains the number of runtime Variable occurrences associated with one schema declaration in an owning Capsule instance: `One` is exactly one, `Optional` is zero or one, `Many` is zero or more, and `Some` is one or more. This is a measure of collection membership, not a property of the declared-value Type. Counting URI members is a collection measure; counting String characters is a value/codec measure. These cannot be unified merely because both yield a number.

## Ownership boundaries

| Concern | Owner |
| --- | --- |
| Schema Variable declaration and its Type identity | Variable / Type |
| Membership of declarations and runtime Variables in Capsule-owned collections | Field domain, exposed by Capsule abstractions |
| Runtime Variable identity and declared-value Type | Variable |
| Referent lookup, reference replacement, and binding | Memory/Reference and the owning policy |
| Member access and Capsule schema authority | Capsule Type and its access policy |
| Encoded bytes and value representation | The value Type and its codec |
| Collection occurrence multiplicity | Field_Cardinality; separate from String characters and encoded bytes |
| Value-internal length | The value Type/codec; not Field_Cardinality |

## Khayyam

Khayyam states the source-level realization of Variable declarations. Its `vr` syntax is documented in [Khayyam → Variable](../khayyam/khayyam.md#variable). This domain does not define grammar, parsing, compiler behavior, or editor behavior.
