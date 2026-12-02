# Type Abstraction

## Abstract

An Abstraction is a Type role that identifies a behavioral contract. The Abstraction and each Type that satisfies it retain distinct identities. The role and its collection contract are declared by [abstraction.kh](protocol/abstraction.kh) and [abstractions.kh](protocol/abstractions.kh).

## Identity and satisfaction

An Abstraction names required behavior through Method contracts. Satisfaction relates an independently identified Type to those requirements; it does not make the Type an instance of the Abstraction Type or merge their identities. In Khayyam, satisfaction is structural: the available Methods of a Type are compared with the required contracts. The complete signature-compatibility and Method-lookup algorithms are not encoded by the current role declarations, so a target's behavior alone does not settle those shared rules.

Type inheritance is a different relation. A child Type keeps its identity while inheriting from its declared parent according to the [Variable Type](../type-variable/type-variable.md) relation. Inherited Methods can contribute to satisfaction of an Abstraction, without making the child and parent the same Type.

An Abstraction contract states what a satisfying Type must provide; it is not itself an implementation of that behavior. The current role contract does not define default executable Methods. A separate declaration of implementation intent is owned by [Type Implements](../type-implements/implements.md) and does not replace satisfaction.

## Signature and implementation boundary

An Abstraction's Method declarations describe required behavior; a satisfying Type supplies the behavior that fulfills those requirements. This distinction does not, by itself, decide whether a particular source form permits a concrete Type in an Abstraction-owned signature, whether a Method can have a default body, or which argument and result variations are compatible. Those are separate language and signature-contract questions. The current Abstraction protocol does not fully encode them, so callers must not infer a universal rule from one target's acceptance or rejection.

## Composition and substitutability

Composing Abstractions accumulates their behavioral requirements. A Type satisfying the composed contract may be used where one of its included requirements is needed, provided the applicable signature-compatibility relation holds. Composition does not create a parent Type relation, transfer executable behavior, or change participant identity.

## Parameterized contracts

A parameterized Abstraction can relate several positions to the same Type selected for a use of that contract. This is a relation among positions in the contract; it does not create a new Type definition, Type_Identifier, runtime value, or instance. Examples of the shared contracts are declared in [assignment.kh](protocol/assignment.kh), [default-value.kh](protocol/default-value.kh), and [assignment-default-value.kh](protocol/assignment-default-value.kh).

## Source and realization boundary

Khayyam expresses the Abstraction role with its source declaration form. The source-role index is in the [Khayyam guide](../khayyam/khayyam.md), and an actual declaration and composition are visible in [error.kh](../../process/error/protocol/error.kh). The meaning of Abstraction identity, its requirements, and satisfaction belongs here; parsing and semantic analysis belong to the Compiler, while dispatch and execution belong to the selected realization.
