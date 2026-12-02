# Inheritance in Khayyam

## Abstract

This document states Khayyam's source form for Variable Type parent declarations and the language-level relations readers need to distinguish around them. The domain meaning of Variable Type identity and inheritance belongs to [Type Variable](../../type-variable/type-variable.md); Abstraction satisfaction belongs to [Type Abstraction](../../type-abstraction/type-abstraction.md).

## Type identity and inheritance

Khayyam writes a Variable Type with its name, the `vr` role, and an optional parent Type:

```khayyam
tp left vr { URI }
tp right vr { URI }
```

Each declaration names its own Type identity. The parent relation makes the parent's declared structure and callable Method set available through the child according to the Type contract; it does not replace the child's identity with the parent's. Two declarations with the same parent are distinct Types, while importing one declaration into many source contexts refers to that same declared Type.

The Type Variable domain owns the general identity and inheritance model. In Khayyam's source form, `tp X vr { Y }` is the declaration that names the parent relation. A child may name a Capsule or an Abstraction as its parent, subject to the applicable Type contract.

A Variable Type may declare additional members and Methods. Method conflict, override, and lookup rules are language and compiler contracts; the concrete rules are summarized under [Method resolution](#method-resolution).

## Abstraction conformance and substitutability

Inheritance and Abstraction satisfaction are separate relations. Naming a parent Type gives the child the inherited contract described above. Satisfying an Abstraction makes a Type eligible at positions whose declared contract is that Abstraction. Neither relation merges Type identities.

For example, if `X` inherits `Y` and `Y` satisfies `ABC`, the inherited contract may allow `X` at an `ABC`-typed position. If sibling Types `X` and `Y` independently satisfy `ABC`, either may be used at an `ABC`-typed position. Their common satisfaction does not make them identical or allow one to replace the other at a position specifically requiring the other's Type.

The structural satisfaction rules and signature compatibility are described in [Abstraction Realization](../abstraction/abstraction.md#abstraction-realization-implicit-satisfaction) and [Polymorphism in Khayyam](../polymorphism/polymorphism.md).

## Import is not inheritance

`tp Name in "uri"` resolves and includes a Type declaration from the addressed source. It preserves that Type's identity; it does not create a child or change the included declaration's parent. A separate `vr` declaration expresses a parent relation. The source-level inclusion relation is described in [Type Include](../../type-include/type-include.md).

Importing a Variable Type into many Capsule declarations refers to the same Type declaration. It does not turn that Type declaration into a runtime instance; the runtime boundary is separate from Khayyam's type-declaration syntax.

## Capsule members

A Capsule body names separately declared Variable Types:

```khayyam
tp item1 vr { URI }
tp item2 vr { URI }

tp CP1 cp {
    item1
    item2
}
```

Each body entry refers to the named Type identity. A reusable declaration such as `Task_Identifier` can be named from many Capsule bodies; independently declared Types remain distinct even when their parent and structure match.

This form states schema membership. It does not specify how a Capsule instance obtains, initializes, stores, or references a runtime value for a member. The Variable Type and member-collection domain contracts own those distinctions.

## Method resolution

A Method declared directly for the receiver Type takes precedence over a Method inherited from its parent. Otherwise, lookup follows the declared parent relation. The inherited Method retains its defining Type as owner; when called through a child Type, the receiver is the child instance.

When a call's declared receiver contract is an Abstraction, the implementation Method is resolved through the satisfying Type's available Method set. The Abstraction remains a required contract and does not itself supply executable behavior. The compiler and target determine how that contract is carried out at a call site.

## Boundaries

- A parent declaration relates distinct Type identities; it does not transfer or merge identity.
- Abstraction satisfaction permits use at an Abstraction-typed position under the language's conformance contract; it does not make satisfying Types identical.
- `in) resolves a Type declaration; it does not add a parent relation.
- A Capsule body names member Variable Types; that syntax does not define construction, initialization, storage, or runtime reference identity.
- Runtime instance identity, reference identity, initialization, scheduling, and memory management belong to their respective runtime and memory contracts.
