---
Title: "Type Abstraction"
---
# Type Abstraction

## Abstract

An Abstraction is an identity-bearing Type role that states required callable behavior. Its role contract composes the shared Type and Method collection contracts in [abstraction.kh](protocol/abstraction.kh); the set of Abstraction Types is declared in [abstractions.kh](protocol/abstractions.kh).

## Identity and requirements

An Abstraction has its own Type identity. Its required behavior is stated through Method contracts. A Type that satisfies those requirements retains its own identity; it does not become an instance of the Abstraction Type, and the two identities are not merged.

Composition accumulates required Abstraction contracts. It does not create a parent-Type relation or transfer executable behavior. A composed contract preserves each included requirement's identity and makes those requirements available through the composed contract.

The Abstraction contract is a specification of behavior. Executable behavior belongs to a satisfying Type and its Method definitions. A declaration of implementation intent, where used for tooling, is separate from actual satisfaction and belongs to [Type Implements](../type-implements/implements.md).

## Satisfaction and substitution

Satisfaction relates an independently identified Type to an Abstraction's required Methods. The Type's declared and inherited Methods must meet the requirements under the applicable owner and signature-compatibility rules. Inheritance and satisfaction are different relations: a child Type inherits from a parent Type, while a Type satisfies an Abstraction by meeting its contract.

A value whose Type satisfies an Abstraction may be used where that Abstraction's contract is required, subject to the applicable method-call and signature rules. This is behavioral substitution; it does not make the value's Type identity equal to the Abstraction identity.

The full compatibility and lookup rules remain open in the shared Method contract. A narrower influencing Type is not automatically substitutable for a broader required position. A result Type's compatibility likewise depends on how the result is produced and observed. Neither substitution claim follows from composition alone.

## Parameterized contracts

A parameterized Abstraction can relate several positions to the same Type selected for a use of that contract. This same-Type relation is distinct from behavioral satisfaction, which admits Types by meeting an Abstraction's required behavior.

A parameterized contract does not by itself imply a general-purpose generic system, a new Type identity, an instance, or a runtime value. Type parameters, dimensions, encoded lengths, and other compile-time facts are not interchangeable merely because they may all appear as parameters in some model. Each relation belongs to the concern whose contract must preserve it.

## Limits of the contract

This role does not by itself select dispatch, provide a shared default implementation, determine a foreign calling convention, or guarantee that a particular Compiler or target implements every compatible substitution. The shared Type Abstraction contract must state those guarantees before a realization's behavior can be generalized.

Behavioral conformance and a parameterized same-Type relation are distinct forms of polymorphism. Their formal equivalence is not assumed; any such claim must compare the rules and assumptions of the particular systems involved.
