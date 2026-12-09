---
Title: "Queue"
Labels: Draft
Start Date: 2026-12-08
---
# Queue

## Abstract
A Queue is a finite sequence state with operations that add at one end and remove from the other. Enqueue adds at the rear; Dequeue removes and returns the front value. The operations obey first-in, first-out order.

## Explanation

### State and operations
The front-to-rear order is the sequence order. Enqueue returns a Queue with one value appended at the rear. Dequeue is defined only for a nonempty Queue and returns the front value together with the remaining Queue. Peek returns that front value without changing the Queue and is defined only for a nonempty Queue. These are value-producing mathematical transitions; they do not prescribe shared mutable storage.

### Realization
A ring buffer, linked structure, or another realization may implement the Queue contract. Computer-specific limits, allocation, and in-place mutation belong to the realizing module.
