---
Title: "Type Capsule"
---
# Type Capsule

## Abstract

A Capsule is a Type role that defines an encapsulation boundary for declared state and behavior. Its Type identity names the contract; a runtime Capsule instance and its representation are separate concerns.

## Responsibility

A Capsule Type defines which state and operations belong to its contract. Its Methods provide the named behavior through which that state is observed or changed, and can enforce the Capsule's domain invariants. The behavior is part of the Type contract, not merely an implementation detail. The Capsule boundary does not prescribe a storage layout, allocation strategy, or runtime lifecycle.

Capsule membership is a declaration-time relation. It does not itself create an instance or runtime reference. The contracts for Variable Types and shared member collections are owned by [Type Variable](../type-variable/type-variable.md) and the applicable member-collection domain.

Access policy is evaluated against the Capsule Type and its declared operations. Whether a member or operation is accessible is a policy on the relevant Type contract; it is not a property of an instance's encoded bytes.

## Khayyam realization

Khayyam expresses a Capsule Type with `tp Name cp { ... }`. The source form and its valid member declarations are described in [Encapsulation in Khayyam](../khayyam/encapsulation/encapsulation.md). The syntax is a realization of this Capsule role, not its definition.
