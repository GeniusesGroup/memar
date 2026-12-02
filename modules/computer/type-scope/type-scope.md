---
Title: "Type Scope"
---
# Type Scope

## Abstract

A Scope is a Type role that defines a semantic boundary. The boundary determines which names, relations, ownership claims, or visibility conditions are in effect within it. Its shared role contract is declared by [scope.kh](protocol/scope.kh).

## Semantic boundary

A Scope is not identical to a block of source text. A lexical block may realize a Scope, but source placement alone does not define the role. A namespace, a module-visibility boundary, a transaction boundary, and a local algorithmic boundary can all require scope-like contracts at different levels. Each boundary's naming, visibility, ownership, and entry/exit rules follow its own contract rather than the syntax construct that happens to contain it.

The Scope Type has its own identity and contract. The entities whose visibility or ownership it governs retain their own identities; membership in a Scope does not make them instances of the Scope Type.

## Khayyam realization

Khayyam expresses a Scope with `tp Name sc { ... }`. This source form names the Scope role. Its semantic range is not defined by the syntax guide's example placement; placement support is a question for a particular language realization or toolchain.
