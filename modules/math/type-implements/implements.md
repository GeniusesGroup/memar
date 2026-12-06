---
Title: "Implements — Tooling-Facing Implementation Intent"
Labels: Draft
Start Date: 2026-07-08
ID: 495413
---
# Implements — Tooling-Facing Implementation Intent

## Abstract
Type_Implements is the independent module for a Type's declared implementation intent: the optional, tooling-facing claim of which Abstractions it intends to satisfy before structural conformance is complete. It is not a fifth Type category, and it does not own structural conformance or runtime realization. The contract is [`Type_Implementation_Intent`](protocol/implements.kh); the checkable conditions are under [`rules/`](rules/README.md). This document states only what those cannot: why the signal exists and what it is not.

## Why a tooling signal
Some abstractions expand to many methods. Scaffolding an incomplete Type needs a reliable intent marker *before* the Type satisfies the target structurally — satisfaction alone has nothing to detect on an unfinished declaration. The language adds no intent keyword; a Type declaration implements `DeclaredAbstractions`, whose influenced [`Abstractions`](../type-abstraction/protocol/abstractions.kh) value receives each claimed target by `Push` from [`Container_Push`](../../computer/adt/container/protocol/push.kh) ([Type → Implementation intent](../type/type.md#implementation-intent)).

## What it is not
It is not runtime type safety, sealing, or a substitute for structural satisfaction. It is not composition of `Type_Implementation_Intent` (or of the target) into the capsule body. Organizations may lint against branching on the declaration at runtime; the contract remains with tooling. The influenced `Abstractions` instance is obtained by the caller before `Push`; tooling-facing bodies type `Error` like any other call and may hand `VoidError` when they disregard that path ([Intent via Type_Implementation_Intent](rules/intent-via-implements/intent-via-implements.md)).

## Where the contract lives
- Protocol: [`protocol/implements.kh`](protocol/implements.kh). The returned collection type is owned with Abstraction: [`../type-abstraction/protocol/abstractions.kh`](../type-abstraction/protocol/abstractions.kh) (composes `Container_Push`).
- Rules: [`rules/intent-via-implements`](rules/intent-via-implements/intent-via-implements.md).
