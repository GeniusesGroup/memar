---
Title: "Math"
Labels: Draft
Start Date: 2026-09-29
ID: "497410"
---
# Math

## Abstract
`modules/math/` is a category for mathematical concepts, not a domain that declares identities for its child modules. Each child module owns its concepts and protocols. This document states the category boundary and shared mathematical conventions used by its modules.

## Introduction

### Motivation
Reference corpora and host languages carry many numeric kinds — fixed widths, platform-chosen sizes, address-sized integers, bytes, runes, complex numbers — and conflating them produces wrong translations and contracts that name a capsule where an abstraction should stand. The tower and its exceptions must be stated once at the protocol layer so every realization and port shares the same mapping rules.

### Methodology
This Draft records positions already established in the sources and in owner rulings carried from the memar-go port; it does not invent widths or concepts the declarations do not yet hold.

## Explanation

### The number tower
A numeric width is named by its number system and its width in bits: `I` for a signed integer, `W` for a whole (unsigned) integer, and `R` for a real number in binary floating point — for example `I16`, `W64`, and `R32` in the Khayyam realization under `modules/math/number/primitive/`. Each such name is a concrete width and therefore a capsule; the concepts it represents — such as [`Signed`](number/protocol/signed.kh), [`Whole`](number/protocol/whole.kh), or [`Binary_Floating_Point`](number/protocol/binary-floating-point.kh) — are abstractions. A decimal floating-point value uses [`Decimal_Floating_Point`](number/protocol/decimal-floating-point.kh). Domain-opaque ordinals stay their own abstractions and are not replaced by a numeric width.

A width name such as `I32` does not by itself promise how overflow behaves (wrapping, panicking, or saturating), whether a conversion or change of width is implicit, which bounds apply when it is used as an index, or what byte order and alignment serialization uses. Those guarantees belong to the contracts and realizations that own each operation or representation. Nor does the width's Capsule identity promise that it is a zero-cost replacement for a host integer; the [Compiler contract](../computer/compiler/compiler.md#how-a-call-against-a-declared-specification-may-be-served) promises no universal cost or mechanism. A migration from a raw host integer to a named width therefore needs to account for the operations and boundaries it relies on; a spelling change alone does not establish drop-in behavior.

Truth values follow the same split: the capsule of one truth value (1 for true and 0 for false) is distinct from the concept of Boolean truth. Propositional algebras are sibling modules under this category — classical two-valued under [Boolean](boolean/boolean.md), orthomodular under [Quantum](quantum/quantum.md), graded under [Fuzzy](fuzzy/fuzzy.md). The word *logic* names the discipline, not a catch-all folder.

Four kinds of value are not numeric widths, even where their bits look like one:
- A complex number is an algebraic concept, not a width; no primitive capsule is a complex width.
- A width whose size the platform chooses, signed or unsigned, may be declared, and its declaration states that its size is the platform's and that it is error-prone. A translation from a language whose integer size is chosen by the platform does not map onto it silently.

The mathematical domains, arithmetic contracts, exact finite-decimal set, computational floating-point formats, modular and p-adic domains, and number classifications are owned by [Number](number/number.md). Its `Number` contract has no fixed result range; concrete bounded capsules state their range and return a checked error when a same-type result cannot fit.

### Mathematical identity and realization
A concept belongs under `modules/math/` when its subject is a mathematical object, structure, relation, or operation, regardless of the representation used to realize it. The category itself declares no child identity; each child module owns that identity. This includes numbers and truth, and structures such as sets, graphs, containers, sequences, arrays, maps, stacks, and queues. [Pagination](pagination/pagination.md) owns successive finite portions of an ordered enumeration.

The shared [Container](container/container.md) position model is mathematical. A shape selects a position domain, and each ElementIndex is a position in that domain. A memory address can itself be an ElementIndex in the whole-memory shape; a bounded region may instead use local positions and define their mapping to addresses. The fact that a computer uses a position for memory access does not change the mathematical role of that position.

A [Sequence](sequence/sequence.md) is a finite ordinal-indexed structure. An [Array](array/array.md) is a finite family over a Cartesian product of position domains. A [Map](map/map.md) is a key-to-value function. Their mathematical contracts are independent of whether a computer realizes them with a contiguous array, linked storage, hashing, a ring buffer, or another representation. Bounded finite cardinality (capacity and available count) is part of Math Container. Physical layout, allocation, atomic access, memory-window effects, and Copy/Clone/Move belong to the realizing Computer modules.

A concept does not move to Math merely because numbers encode or measure it:
- a span or an instant of time belongs to `modules/time/` (`modules/time/README.md`);
- a character or an octet of an encoding belongs to `modules/computer/codec/`.

Open questions on the tower, common numeric abstractions, and owner notes on library-implemented types are tracked in the paired handoff.
