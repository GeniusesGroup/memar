---
Title: "Abstract Data Types"
Labels: Draft
Start Date: 2026-09-29
ID: "497411"
---
# Abstract Data Types

## Abstract
This document records selected mappings from the repository's earlier Abstract Data Type grouping. `ADT` is a label for a kind of abstraction, not a domain or owning module. Placement follows the layer each contract states: an abstract mathematical structure and its defining operations belong under `modules/math/`; a computer realization or computer-specific operation contract belongs under `modules/computer/`. The folder name `modules/computer/adt/` is legacy organization, not evidence that every concept in it is a Computer concept. The label `ADT` may describe a protocol without owning it.

## Explanation

### Subject ownership
Set and Graph have been moved to `modules/math/`, where their mathematical concepts are owned. The remaining contents under `modules/computer/adt/` must be classified by what each contract means; this document does not treat that directory as a normative inventory or a parent domain.

### Mathematical contracts and computer realizations
An abstract data type is a mathematical specification of operations and their meaning; a data structure is one way a computer realizes that specification. The label `ADT` may mark such a specification, but it does not own the concepts or force them under Computer. Set and Graph have moved to Math as mathematical structures. A finite sequence is a mathematical object, but the computer contract remains under Computer. The former `ADT_List` is now `Computer_List`: it composes `Computer_Container`, `Head` returns a container element, and `Tail` returns the sequence after its first element. A separate mathematical sequence contract still needs an element-type parameter that Khayyam does not currently model, so it is not declared as a misleading partial type. Array, HashTable, Stack, Queue, and Container protocols describe computer data-structure operations. Their mathematical specifications belong under Math only where they add mathematical laws or behavior. Copy/Clone/Move remain computer memory operations.

### Empty, Nil, and Null
These are separate state abstractions, not one universal `ADT` capability. `Empty` reports a type-defined empty state and lives in `modules/math/type/protocol/empty.kh`. `Nil` reports absent reference state and lives with `modules/computer/memory/reference/`; it is not the type-theory `nil` constructor for a List. `Null` reports an unset optional value and lives with the Type protocols. These are distinct contracts, not a universal `ADT` capability.

The former `tp ADT` umbrella was removed because it forced unrelated state predicates onto every composed type. Container-like abstractions, HashTable, Storage_Page, Storage_Block, and Identifier compose `Empty` directly; the general Capsule and Error do not. An absent Error result is a method-result convention, not a state that the Error occurrence itself reports.

### Established translations
- A dynamically sized ordered run — a slice in the reference corpus — is realized as `Array_Dynamic` (`modules/computer/adt/array/protocol/dynamic.kh`).
- An associative map is realized as `Array_Associative` (`modules/computer/adt/array/protocol/associative.kh`).
- The unconstrained element position in a raw ADT protocol is `Container_Element` only (`modules/computer/adt/container/protocol/element.kh`); domain protocols take and return their own element types, not `Container_Element`.

## Changelog

- 2026-11-23: Placed `Nil` with Memory_Reference and `Null` with Type; Error no longer composes reference or empty-state predicates. Reclassified the computer sequence protocol as `Computer_List` and corrected `Tail` to return the remaining sequence.
- 2026-11-22: Following independent contract review, retired the `ADT` umbrella abstraction. `Empty`, `Nil`, and `Null` remain distinct; containers, HashTable, storage pages/blocks, and Identifier compose the Type-owned `Empty` capability directly, and Capsule no longer inherits collection absence predicates.
