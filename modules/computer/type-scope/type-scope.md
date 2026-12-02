---
Title: "Type Scope"
---
# Type Scope

## Abstract

A Scope is a Type role that defines a semantic boundary. Its shared role contract is declared in [scope.kh](protocol/scope.kh).

## Semantic boundary

A Scope determines which names, relations, ownership claims, or visibility conditions apply within the boundary it defines. A Scope is not identical to a block of source text. A lexical block may realize a Scope, but placement alone does not define the semantic role.

A namespace boundary, a module-visibility boundary, a transaction boundary, and a local algorithmic boundary may each need a Scope contract. Their naming, visibility, ownership, and entry/exit rules follow their own domain contract; they are not one universal hierarchy.

The Scope Type has its own identity and contract. The entities whose visibility or ownership it governs retain their own identities. Membership in a Scope does not make those entities instances of the Scope Type.

This document defines the concept, not the placement rules or analysis of a particular language or Compiler. A realization may apply a Scope at any boundary its own contract supports.
