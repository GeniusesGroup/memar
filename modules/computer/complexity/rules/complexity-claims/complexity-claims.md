---
Title: "Complexity Claims"
Labels: Draft
Start Date: 2026-11-23
---
# Complexity Claims
A rule of this repository, held by [Computational Complexity](../../complexity.md), whose subject is the resource growth of computational operations. It governs complexity claims in abstractions, protocols, and descriptions of realizations.

## The rule
- **Scope every complexity claim.** Name the operation; each input-size variable and what it measures; the resource measured (such as operation count, elapsed time under a specified machine model, auxiliary space, or another resource); the case being bounded (worst case, average or expected case, amortized, or another defined case); and the asymptotic bound. Define any assumptions needed to make the input sizes and resource costs meaningful.
- **Use notation for the claim it makes.** Big-O is an upper bound, not by itself an exact, tight, or lower bound. State a tight bound or lower bound with notation and assumptions that support that claim. A time bound based on elementary operation count is not a wall-clock guarantee unless the contract also states the relevant machine and timing model.
- **Separate a protocol guarantee from a realization's analysis.** A bound in an abstraction is a requirement every conforming realization must satisfy. A bound describing one implementation belongs with that realization and must name its scope and assumptions; it does not silently become a requirement of the abstraction.
- **Infer no cost from abstract behavior alone.** A mathematical set, lack of semantic order, identifier key, or operation name does not specify a search procedure, index, storage layout, or asymptotic bound. If no bound is stated, complexity is unspecified by that contract. A linear scan through n elements has O(n) worst-case operation count under constant-cost comparisons; another realization may have a different bound.
- **Keep related resource claims together.** State multiple resource bounds for one operation in its existing human-facing companion, rather than creating a new sidecar filename for each resource. Use the Type's existing companion convention (for example, .eng.kh for English) for human-readable claims. A claim that needs machine-checkable semantics must be modeled as a first-class contract, not as a new suffix convention.

## Why it exists
A bound is useful only when its variables and assumptions identify what grows and what is counted. Keeping one owner for resource-growth claims lets an operation state time and space together, while separating guarantees from implementation observations prevents a realization detail from narrowing or misrepresenting an abstract contract.

## What this rule does not claim
- It does not require every operation to promise a complexity bound.
- It does not prescribe a data structure or require every realization to use the same algorithm.
- It does not claim wall-clock duration from an operation-count bound alone.
- It does not establish which resource or complexity class a particular operation has without evidence.
