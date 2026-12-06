---
Title: "Categories Are Roles, Not a Hierarchy"
Labels: Draft
Start Date: 2026-11-09
---
# Categories Are Roles, Not a Hierarchy
A rule of this repository, held for [Type](../../type.md), for the operational checks of [Type Roles and Type Inheritance](../../type.md#type-roles-and-type-inheritance). It applies when classifying a Type or relating Capsule, Method, Abstraction, Scope, and Variable Type.

## The rule
- **Type roles do not form a universal inheritance taxonomy.** Capsule, Method, Abstraction, Scope, and Variable Type name different semantic responsibilities; membership in one role does not automatically create a parent relation to another.
- **A Type may inherit another Type through an explicit parent relation.** The child keeps its own Type identity and gains the parent's declared structure and callable methods under the inheritance contract.
- **Abstraction conformance is a separate relation.** Any Type meeting an Abstraction's requirements may substitute at a position whose contract names that Abstraction; conformance alone does not make concrete Types identical or interchangeable at a concrete-Type position.
- **Relate Type identities by named connections** (inherits, conforms, attaches to, extends) — do not infer relations from role labels or structural resemblance alone.
- **Abstractions stay pure specifications:** no method bodies and no default implementations on an Abstraction ([Explicit Behavior Ownership](../explicit-behavior-ownership/explicit-behavior-ownership.md)).

## Why it exists
Keeps agents from importing OOP taxonomic habits when applying Memar's Type model.

## Keep it or drop it
An organization may keep a keyword-driven taxonomy and remain outside this rule; it then accepts diluted categories.

## What this rule does not claim
- It does not define the Khayyam syntax or compiler realization for the Variable Type role.
- It is enforced by no check this repository runs today.
