---
Title: "Container Rule — A Collection Composes the Container"
Labels: Draft
Start Date: 2026-11-17
---
# Container Rule — A Collection Composes the Container
A rule of this repository, held for Math Container. The owner stated it on 2026-11-17, from `Group_Identifiers` having been given its own `Count` and a `W32` position.

## The rule
- **A collection is one abstraction in its own file.** It does not share the file of the element it holds ([File Layout](../../../../../bundles/khayyam/rules/file-layout/file-layout.md)).
- **The collection composes the container operations it offers.** Reading one element is `Container_GetElement`. Counting an element is `Container_Count`. Asking whether an element is present is `Container_Contain`. Those abstractions already declare `GetElement`, `Count`, and `Contain`. A collection does not declare those methods again.
- **The element composes `Container_Element`.** That is how a domain element is the element the container operations take and return.
- **An abstraction's method names an abstraction.** A position is `ElementIndex`. A length is `NumberOfElement`. `W32` is a capsule, one realization, and an abstraction's method does not name a realization.

## Why it exists
`Count` and `GetElement` were written again on each collection, and the position was `W32`. The second `Count` is a different method from the container's `Count`, so a realization cannot satisfy both with one method, and the width fixes every implementation to 32 bits. The container module already holds the operations.

## Keep it or drop it
An organization may declare a private count and a fixed-width index on each collection and remain outside this rule, at the cost that each collection invents the container again.

## What this rule does not claim
- It does not claim `Container_Count` is the occupied length. `Count` takes an element. Finite cardinality is `FiniteContainer_NumberOfElement` / `GetNumberOfElement`.
- It does not rewrite a storage operation that is also spelled `Count` and returns a number of versions. That operation is not the container's `Count`.
- It does not forbid a capsule in a method whose receiver is a capsule.
