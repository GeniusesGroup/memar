---
Title: "Inheritance in Khayyam"
Start Date: "2026-07-10"
ID: 495467
---
# Inheritance in Khayyam
This document defines Type inheritance, Variable-Type declarations, inherited member lookup, Abstraction conformance, and their distinct identity rules in Khayyam.

## Abstract

A Variable is a Type role, not a runtime binding declaration. `tp X vr { Y }` declares a Variable Type `X` that inherits the declared structure and callable method set of parent Type `Y`. The child has its own Type identity and human-facing name. An inherited method can be called directly on an `X` instance; its declaration and implementation remain owned by the Type where it was written, while the call receiver is the `X` instance.

Inheritance and Abstraction conformance are distinct relations. A Type may inherit properties from a parent and may satisfy one or more Abstractions. A reference whose declared contract is an Abstraction may target any Type that satisfies that Abstraction. Neither relation transfers Type identity. Import with `in` resolves a declaration and does not express inheritance.

This document does not define construction, reference creation, storage strategy, or scheduling. Those belong to the applicable runtime and memory contracts; the language does not mandate GC, stack allocation, heap allocation, or a single ownership strategy.

## Type identity and inheritance

A Type declaration has a stable nominal identity in its defining context. A child Type receives its own `Type_Identifier`; the parent keeps its own identity. Inheritance links the two identities and makes the parent's declared structure and methods available through the child Type. It does not rename the parent, copy the parent identifier, or merge the two Type definitions.

A declaration such as `tp Task_Identifier vr` defines one Variable Type. Importing that declaration into many Capsules refers to that same Type identity. When a Capsule needs a distinct Variable Type, it declares a different Type identity, even if that Type has the same parent and structure.

`tp X vr { Y }` is the explicit inheritance form. `Y` may be a Capsule or an Abstraction:

- When `Y` is a Capsule, `X` inherits its declared structure and callable methods. A call such as `x.GetURI()` is resolved through `X`'s inherited method set and executes the implementation declared on `Y`, with `x` as the receiver.
- When `Y` is an Abstraction, `X` inherits its required method contract. The Abstraction supplies no implementation. A runtime referent of a Variable Type based on that Abstraction may be any Type that satisfies the Abstraction.

A Variable Type may declare additional members and methods of its own. An explicitly declared child method with the same method name and compatible signature overrides the inherited method for the child. A conflicting signature is a type-definition error. Inheritance cycles are invalid.

## Abstraction conformance and substitutability

Abstraction satisfaction is checked by the rules in [Abstraction Realization](../abstraction/abstraction.md#abstraction-realization-implicit-satisfaction). A Type satisfies an Abstraction when its methods meet that Abstraction's declared requirements. Where a signature or Variable Type names an Abstraction as its contract, any satisfying Type is an eligible referent.

For example, if `X` inherits `Y` and `Y` satisfies `ABC`, `X` carries `Y`'s inherited contract and may substitute for `Y` where the parent contract permits. If sibling Types `X` and `Y` independently satisfy `ABC`, either may be used at an `ABC`-typed position. In both cases their Type identities remain distinct. Shared Abstraction conformance alone does not let sibling `X` replace `Y` at a position that specifically requires `Y`; the contract must be widened to `ABC` for that substitution.

## Import is not inheritance

`tp Name in "uri"` resolves and includes the named Type declaration from the addressed source. The import preserves the included Type's identity. It does not create a child, change the included Type's parent, or transfer parent members. A separate `vr` Type declaration expresses inheritance.

There is one Type declaration namespace: imports name Types, including Variable Types. Whether a source body names a runtime value and how a runtime companion describes it are runtime-contract questions; neither changes a Variable Type into an instance.

## Capsule members

A Capsule body may refer to Variable Types declared elsewhere:

```khayyam
// Variable Types are declared and identified independently.
tp item1 vr { URI }
tp item2 vr { URI }

tp CP1 cp {
    item1
    item2
}
```

Each entry in `CP1` refers to the Type identity named by that entry. A shared declaration such as `Task_Identifier` can appear in many Capsule bodies with the same identity. Independently declared Types remain distinct. The Capsule body does not repeat a value Type beside the member name and does not mint an identity by searching the body.

This section specifies schema membership. It does not specify how a Capsule instance obtains, initializes, stores, or references a runtime value for each member. Those semantics are owned by the runtime and Memory/Reference contracts.

## Method resolution

A method declared directly on the receiver Type has precedence over a method inherited from its parent. Otherwise, lookup follows the declared parent relation until it finds the method. The inherited method keeps its defining Type as its owner; execution receives the child instance as `self`. A call on `X` may therefore resolve to a method declared on `Y` without changing either Type's identity.

When the declared receiver is an Abstraction, lookup uses the satisfying runtime Type's method that fulfills the Abstraction's signature. The Abstraction itself remains a contract and never owns executable method bodies.

## Boundaries

- Type inheritance transfers declared Type structure and method availability; it does not transfer Type identity.
- Abstraction satisfaction permits substitution at Abstraction-typed positions; it does not merge the satisfying Types.
- `in` imports a Type identity; it does not create an inheritance edge.
- Capsule composition records member Types; it does not define runtime construction or storage.
- Runtime instance identity, referent identity, initialization, scheduling, and memory management are outside this language-level inheritance contract.
