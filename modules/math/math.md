---
Title: "Math"
Labels: Draft
Start Date: 2026-09-29
ID: "497410"
---
# Math

## Abstract
`modules/math/` is a category for mathematical concepts, not a domain that declares identities for its child modules. Each child module owns its concepts and protocols. This document states the category boundary and records shared mathematical conventions already established here, including number-width notation and the distinction between a truth value and its mathematical concept.

## Introduction

### Motivation
Reference corpora and host languages carry many numeric kinds — fixed widths, platform-chosen sizes, address-sized integers, bytes, runes, complex numbers — and conflating them produces wrong translations and contracts that name a capsule where an abstraction should stand. The tower and its exceptions must be stated once at the protocol layer so every realization and port shares the same mapping rules.

### Methodology
This Draft records positions already established in the sources and in owner rulings carried from the memar-go port; it does not invent widths or concepts the declarations do not yet hold.

## Explanation

### The number tower
A numeric width is named by its number system and its width in bits: `I` for a signed integer, `W` for a whole (unsigned) integer, and `R` for a real number in floating point — for example `I16`, `W64`, and `R32` in the Khayyam realization under `modules/math/`. Each such name is a concrete width and therefore a capsule; the concept a width is an instance of — such as `Signed` or [`Float`](float/protocol/float.kh) — is an abstraction. A protocol that needs a floating magnitude imports [`Float`](float/protocol/float.kh); realization may bind any numeric width. Domain-opaque ordinals stay their own abstractions and are not replaced by `Float`.

A width name such as `I32` does not by itself promise how overflow behaves (wrapping, panicking, or saturating), whether a conversion or change of width is implicit, which bounds apply when it is used as an index, or what byte order and alignment serialization uses. Those guarantees belong to the contracts and realizations that own each operation or representation. Nor does the width's Capsule identity promise that it is a zero-cost replacement for a host integer; the [Compiler contract](../computer/compiler/compiler.md#how-a-call-against-a-declared-specification-may-be-served) promises no universal cost or mechanism. A migration from a raw host integer to a named width therefore needs to account for the operations and boundaries it relies on; a spelling change alone does not establish drop-in behavior.

Truth values follow the same split: the capsule of one truth value (1 for true and 0 for false) is distinct from the concept of Boolean truth. Propositional algebras are sibling modules under this category — classical two-valued under [Boolean](boolean/boolean.md), orthomodular under [Quantum](quantum/quantum.md), graded under [Fuzzy](fuzzy/fuzzy.md). The word *logic* names the discipline, not a catch-all folder.

Four kinds of value are not numeric widths, even where their bits look like one:
- A complex number is an algebraic concept, not a width; no primitive capsule is a complex width.
- A width whose size the platform chooses, signed or unsigned, may be declared, and its declaration states that its size is the platform's and that it is error-prone. A translation from a language whose integer size is chosen by the platform does not map onto it silently.

### Realization membership
A concept belongs under `modules/math/` when its subject is a mathematical object, structure, relation, or operation, regardless of the representation used to realize it. The category itself declares no child identity; each child module owns that identity. This includes number and truth concepts, and also structures such as sets and graphs. Successive finite portions of an ordered enumeration belong with [Pagination](pagination/pagination.md). A finite sequence's mathematical definition belongs with [Sequence](sequence/sequence.md); a concrete array or linked representation belongs with its computer realization.

A concept does not move to Math merely because numbers encode or measure it:
- a span or an instant of time belongs to `modules/time/` (`modules/time/README.md`);
- an index as a mathematical ordinal belongs with its mathematical number system, while an operation that addresses an element in a computer container belongs with that container protocol;
- an address in memory belongs to `modules/computer/memory/address/` (`modules/computer/memory/address/README.md`);
- a character or an octet of an encoding belongs to `modules/computer/codec/`.

Open questions on the tower, common numeric abstractions, and owner notes on library-implemented types are tracked in the paired handoff.
