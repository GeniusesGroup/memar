---
Title: "Capsule Membership and Access"
---
# Capsule Membership and Access

## Abstract

This document defines the boundary between Capsule membership and access policy. It is a concept-level companion to [Type Capsule](type-capsule.md), not a description of any language's declaration syntax.

## Declared members and Methods

A Capsule associates member contracts and Methods with one owning Type. Membership says which contracts participate in that Capsule. It does not alone determine who may name, inspect, mutate, or replace a member. Those decisions need an explicit policy and enforcement boundary owned by the relevant authorization and Type-use contracts.

A Method is one way a Capsule exposes behavior. The existence of a Method does not imply that every member is reachable through it, and membership does not imply that member access must always pass through a Method. Those are policy and language decisions, not consequences of the Capsule relation alone.

## Capsule structure and privacy

Capsule structure is the relation among its member contracts, Methods, and owning Type. This section does not assert universal privacy: Capsule membership alone does not make a member private or public and does not select an access policy.

## Nested contracts

A Capsule containing another Type does not absorb the contained Type's identity or contract. If a Method returns a value of that Type, the returned value follows its own Type contract. The containing Capsule's membership relation does not by itself grant control over behavior reachable through that value.

## State, bindings, and lifecycle

Changing a member value, changing which value a binding denotes, and changing the runtime state of a referent are different operations. Capsule membership alone does not decide which operation is allowed. The applicable Variable, Memory/Reference, lifecycle, authorization, and runtime contracts own those decisions.

A Capsule contract also does not imply that a value is immutable merely because a particular Method set lacks an operation. The guarantee depends on the complete reachable behavior and applicable reference-sharing rules, not on the member relation in isolation.

## Boundary

Capsule membership does not decide primitive behavior, constant initialization, access rights, mutability, or lifecycle. Each is a separate contract and remains with its domain owner.
