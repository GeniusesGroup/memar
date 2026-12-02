---
Title: "Type Capsule"
---
# Type Capsule

## Abstract

A Capsule is an identity-bearing Type role that groups member contracts and callable behavior behind one owning Type. Its shared role contract is declared in [capsule.kh](protocol/capsule.kh).

## Responsibility

A Capsule defines a boundary for its declared member set and its Methods. A member's Type identity remains distinct from the Capsule's Type identity. A Method belongs to its own Type identity and relates to the Type that owns its behavior.

Membership establishes a structural relation. It does not, by itself, grant access, declare that a member is public or private, transfer the member's identity, instantiate a runtime value, or decide whether a member can be replaced. Applicable access policy, binding, lifecycle, and mutation rules belong to their own domains.

## Member contracts

The Capsule contract composes the shared Fields and Methods collection surfaces. Type Field owns the meaning of Field membership and collection operations; the owning Type gives its members their domain meaning. Type Method owns callable behavior and its receiver relation. Capsule is the boundary that relates those member contracts to one owning Type.

A Capsule that contains a member Type does not thereby gain that member's internal behavior or policy. A value returned through a Method carries the contract of its own Type; membership alone does not make the value's behavior private or public.

## Boundaries

Capsule membership, Field declaration, runtime value, and binding are separate concerns. The Type Capsule role does not create a member instance or select its runtime storage. It also does not define one universal visibility modifier, mutability model, lifecycle, or method implementation strategy.
