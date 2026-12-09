---
Title: "Stack"
Labels: Draft
Start Date: 2026-12-08
---
# Stack

## Abstract
A Stack is a finite sequence state with operations that add and remove at one distinguished end. The end is the top. Push places the new value at the top; Pop removes and returns the top value. The operations obey last-in, first-out order.

## Explanation

### State and operations
The bottom-to-top order is the sequence order. Push returns a Stack with one value appended at the top. Pop is defined only for a nonempty Stack and returns that top value together with the remaining Stack. Peek returns the top value without changing the Stack and is defined only for a nonempty Stack. These are value-producing mathematical transitions; they do not prescribe shared mutable storage.

### Realization
An array, linked structure, or another realization may implement the Stack contract. Computer-specific limits, allocation, and in-place mutation belong to the realizing module.
