---
Title: "Abstraction Contract and Realization Types"
Labels: Draft
Start Date: 2026-11-29
---
# Abstraction Contract and Realization Types
A rule of this repository, held for [Type](../../type.md), for the operational checks of [Abstraction - Type as Specification](../../type.md#abstraction--type-as-specification). It applies when designing an Abstraction's type relations and when a Type realizes its behavior.

## The rule
- **State the required behavior at the contract boundary.** When callers need only behavior shared by several concrete Types, an Abstraction names that behavior; a realization's concrete Type is not promoted into the contract solely because the implementation uses it.
- **Name a type relation only when the contract requires it.** If multiple positions require one Type, declare that Type at each position in the Method signature. Do not add a type parameter merely to carry a realization's implementation choice.
- **Keep implementation-specific type use with the realizing Type.** A realization may use its concrete Types and their methods to carry out the contract. That choice does not change the types callers see in the Abstraction's signature or give them access to implementation-only methods.
- **Declare concrete access only when callers require it.** If callers need a concrete result or type-specific behavior, that requirement belongs in an explicit contract owned by the domain that needs it; it cannot be inferred from one realization.
- **Do not multiply contracts for implementation variants.** A concrete type choice alone does not justify another Abstraction or a parameterized version of a shared contract. A distinct contract is justified when the required behavior or a required type relation is distinct.

## Why it exists
An Abstraction states the behavior a caller can rely on. Propagating each implementation's concrete type into that contract adds type-system bookkeeping without adding a behavior requirement. Keeping the boundary and the realization's internal choices distinct lets one contract serve different Types while each realizing Type owns its methods, consistent with [Explicit Behavior Ownership](../explicit-behavior-ownership/explicit-behavior-ownership.md).

## Keep it or drop it
An organization may choose to expose implementation Types in its contracts; it then accepts coupling between callers and those realizations.

## What this rule does not claim
- It does not define type-parameter syntax; the Khayyam source forms and Method contract specify the available declarations.
- It does not grant result covariance, type coercion, or any other signature compatibility that the language's conformance rules do not state.
- It does not require every caller to use an Abstraction when a domain contract genuinely requires one concrete Type.
- It does not prescribe a realization's storage or internal representation.
