---
Title: "Intent via Type_Implementation_Intent"
Labels: Draft
Start Date: 2026-11-14
---
# Intent via Type_Implementation_Intent
This rule is the checkable condition for how a type declares the abstractions it intends to implement. The protocol is [`protocol/implements.kh`](../../protocol/implements.kh). Owner corrections of 2026-11-14 are recorded on task `20261114-T094324Z-22560`.

## The rule
- **A target name appearing in a Type's body does not by itself declare implementation intent.** A target is named through the Type's `DeclaredAbstractions` contract.
- **Intent is not declared by embedding `Type_Implementation_Intent` in the target.** A Type declares intent by satisfying `DeclaredAbstractions` with the matching contract.
- **`DeclaredAbstractions` returns and fills the exact `sequence` Variable Type.** [`Sequence_Append`](../../../sequence/protocol/sequence-append.kh) returns `sequence`, whose parent `Sequence` includes that contract. Each claimed target is `sequence.Append(Target)(sequence)`, writing the returned sequence to the same caller-owned slot. This does not claim in-place mutation or parent-to-child conversion. Do not invent a parallel add API, route through a place-choosing Add, or introduce a realizing capsule in every caller only to call `Make` then Add.
- **An abstraction may carry owner-authorized intent metadata in a companion `<base>.implements.kh`.** The companion's DeclaredAbstractions names that abstraction as its receiver and lists intended targets by Append. For a service-specific request or response observer, the general observer is listed here; the specific observer declares GetRequest or GetResponse with its own service value type instead of composing that generic target. This companion is tooling metadata, not a default implementation of the abstraction's runtime behavior. Declared intent remains separate from structural conformance and establishes no general return-variance rule.
- **Opt-in and tooling-facing.** Implement `DeclaredAbstractions` only when a discoverable pre-completion signal is wanted. It is not a runtime seal and not a substitute for structural satisfaction of the claimed targets.
- **One method names every claimed target.** Domain-specific empty markers are not needed for disambiguation once `DeclaredAbstractions` returns the set. `Error` no longer carries `ImplementsError`/`ImplError`; other modules still holding a private marker migrate the same way when next changed.
- **The `sequence` slot belongs to the caller.** [`DeclaredAbstractions`](../../protocol/implements.kh) names the exact `sequence` Variable Type. The [Variable definition/runtime boundary](../../../type-variable/type-variable.md#definition-and-runtime-boundary) leaves instance creation to the caller; a `vr` does not create the instance. The body does **not** construct the sequence; it returns each appended value into that same slot. Obtaining a usable sequence before the call is the caller's Construction obligation. Do not invent `Make`/`Add` scaffolding inside `DeclaredAbstractions` bodies to paper over that obligation.

## Why
Structural satisfaction cannot signal intent before a capsule is complete. Composing the target — or composing `Type_Implementation_Intent` itself — into the capsule body was read as that signal and is the wrong construct. `Append` returns the updated sequence through the caller-owned slot; no parallel add API or construction inside the body is needed ([Type → Implementation intent](../../../type/type.md#implementation-intent)).

## Keep it or drop it
An organization may omit pre-completion intent signals and rely only on structural satisfaction; it then accepts that incomplete capsules are invisible to scaffolding tools.

## What this rule does not claim
- It does not change how structural satisfaction of the *claimed* targets is judged.
- It does not invent a Construction library for `sequence`; it only places the caller-owned slot obligation on the caller of `DeclaredAbstractions`.
- It is enforced by no check this repository runs today; a linter or codegen service may adopt it later.
