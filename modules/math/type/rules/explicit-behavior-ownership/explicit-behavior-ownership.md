---
Title: "Explicit Behavior Ownership"
Labels: Draft
Start Date: 2026-11-09
---
# Explicit Behavior Ownership
A rule of this repository, held for [Type](../../type.md), for the operational checks of [Explicit Behavior Ownership](../../type.md#explicit-behavior-ownership). It applies when designing, implementing, or reviewing methods on Types.

## The rule
- **Every method has exactly one definition owner.** A method inherited through an explicit Type parent remains owned by its declaring Type; the child does not receive a copied definition. The source-level parent relation and method lookup must be navigable so readers and tools can answer where the method was defined and why it is available on the child.
- **Never default-implement.** If many components share logic, generate their explicit methods from the single source of truth — generated members must be visible and auditable.
- **Delegate visibly where behavior is forwarded by composition:** the delegating component's source names the target. Inheritance is a separate declared Type relation, not delegation.
- **Multiple delegation targets are fine** when each relationship is explicit in source.
- **No runtime injection:** dynamic proxies or reflection-added methods violate ownership — the source must reflect the full method set.
- **Generation and macro boundary:** if expanded behavior is not readable and navigable without special tooling, reject it or make it transparent.
- **Abstractions stay pure:** no default method bodies on an Abstraction; every implementing Capsule owns each required method explicitly.

## Why it exists
Absorbed from the former Type Practice companion; the Explanation states the principle, and this rule states the checks a reviewer runs.

## Keep it or drop it
An organization may keep implicit behavior transfer and remain outside this rule; it then accepts ownership ambiguity as a standing cost.

## What this rule does not claim
- It does not prohibit explicit Type inheritance or Abstraction extension. Inheritance must preserve independent Type identities, one method definition owner, and navigable lookup.
- It is enforced by no check this repository runs today.
