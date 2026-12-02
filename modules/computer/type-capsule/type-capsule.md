---
Title: "Type Capsule"
---
# Type Capsule

## Abstract

A Capsule is a Type role that defines an encapsulation boundary for its Fields and Methods. Its Type identity identifies the contract; the identity of each member Variable Type remains with that Type.

## Responsibility

A Capsule Type defines which member values and operations belong to its contract. Its Methods provide the named behavior through which those members are observed or changed and express the Capsule's domain invariants.

Capsule member access follows the applicable Type and operation policy under [Type_Use_Authorization](../authorization/protocol/type-use-authorization.eng.kh). The Capsule contract and its member Types retain their own Type identities.

## Member contracts

The Capsule contract uses the shared [Fields](../type-field/protocol/fields.kh) collection and [Methods](../type-method/protocol/methods.kh) collection. [Type Field](../type-field/type-field.md) defines the Field role and generic collection surface. Capsule owns the meaning of its members.
