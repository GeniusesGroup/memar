---
Title: "Sequence"
Labels: Draft
Start Date: 2026-12-07
---
# Sequence

## Abstract
A finite Sequence is a value assignment over a finite ordinal position domain. Its positions are ordered, and equal values at distinct positions remain distinct occurrences. Sequence specializes the shared shape-relative Container position model.

## Introduction

### Motivation
A mathematical contract for ordered finite sequences lets structures share operations without depending on a particular representation.

### Methodology
Sequence is an indexed family whose position domain is a finite ordinal. The general position and finite-cardinality concepts belong to [Container](../container/container.md); Sequence adds ordinal order and sequence operations.

## Explanation

### Finite sequence
A finite sequence of length n is a function from an n-element ordinal domain to a value set. This module uses the zero-based domain {0, ..., n−1}. Length zero is valid and has no member positions. The length counts positions, not distinct values.

### Position
A sequence position is an ElementIndex whose domain is the finite ordinal selected by the sequence's shape. Sequence_OrdinalIndex gives a position its ordinal successor and predecessor operations; each returns an error at the final or initial position respectively, and neither wraps. ElementIndex names shape-relative positions across domains; ordinal successor and predecessor belong to Sequence_OrdinalIndex. A position is valid only relative to its sequence shape.

### Cardinality
NumberOfElement names the finite cardinality of Container positions and is owned by Math/Container. Sequence uses that shared measure as its length.

### Sequence operations
Head observes the value at the first position and is defined only for a nonempty Sequence. Tail returns the suffix after the first position; the empty Sequence has no Head or Tail.

Reverse returns the sequence with its order reversed. Concat places every position of the left sequence before every position of the right sequence and preserves each occurrence. SplitAt takes an Offset measured as the number of positions before a boundary; valid boundaries range from zero through the sequence length, so either side may be empty. Index searches the sequence window selected by Offset and Limit and returns the first matching ElementIndex. LastIndex searches the whole sequence from the end and returns the final matching ElementIndex. GetLastElementIndex is separate: it returns the last valid ElementIndex regardless of the value stored there, and is defined only for a nonempty Sequence.

Append places one element after the last position. Prepend places one element before the first position and shifts later positions. Insert places one element at a boundary named by Offset. Delete removes a contiguous run of positions starting at an ElementIndex. Replace substitutes equal occurrences up to a caller limit. Shift removes the first position and returns that element with the remaining Sequence. RemoveLast removes the last position and returns that element with the remaining Sequence. Resize sets length: truncation keeps the prefix; extension appends the given fill element at each new position. There is no separate Math operation named Add or Push on Sequence: Append is the end-placement law; Push belongs to Stack.

### Order on values
Sequence identity does not order its element values. Sort and lexicographic Compare take an explicit Element_Ordering relation on those values. Sort returns a same-length permutation that is nondecreasing under that operator. Compare returns Ordering by ordinary lexicographic order: the first differing position decides; a proper prefix is less than its extension. This is not length-lex order, and the result is not a shared-prefix count.
