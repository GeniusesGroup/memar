---
Title: "Computational Complexity"
Labels: Draft
Start Date: 2026-11-23
---
# Computational Complexity

## Abstract
Computational Complexity describes how a computational operation's use of a measured resource grows with the size of its input, under an explicit analysis model. It provides a shared home for time, space, and other resource-growth claims used by computer contracts and their realizations. Its Khayyam abstraction is [Computational_Complexity](./protocol/computational-complexity.kh); the human-facing description is carried by its language companion.

## Placement
This concept belongs under computer because it analyzes the resources consumed by computation, including an operation's abstract work and memory use. A deadline or observed duration may constrain a particular activity, but neither defines algorithmic resource growth. Complexity analysis is independent of the environment selected to exercise an artifact.

Computational Complexity does not choose a data structure, storage representation, or implementation. It describes a bound only when an operation, resource, input-size measure, analysis model, and case are stated. Its normative contract is [Complexity Claims](./rules/complexity-claims/complexity-claims.md).

## Boundaries
Big-O notation states an asymptotic upper bound; by itself it does not state a tight bound, a lower bound, or measured wall-clock duration. A bound over elementary operations depends on the stated cost model for those operations. An expected or average bound, an amortized bound, and a worst-case bound are distinct claims and must be labeled as such.

An abstract data type's mathematical behavior does not select the algorithm used to realize it. For example, an unordered collection does not alone determine how membership is found. A realization that checks every element in turn has a linear worst-case membership search in the collection size; an indexed realization may have a different bound. A protocol makes one of these a requirement only when it states the bound at the scope of its contract.
