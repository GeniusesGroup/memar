---
Title: "Type Method"
---
# Type Method

## Abstract

A Method is an identity-bearing Type role for callable behavior. Its shared role contract and collection contract are declared in [method.kh](protocol/method.kh) and [methods.kh](protocol/methods.kh).

## Method identity and ownership

A Method definition has its own Type identity, distinct from the identity of its receiver Type. The receiver relation identifies the Type that owns the callable behavior. Naming a receiver does not merge the Method and receiver identities.

A Method has one definition owner. A child Type may expose an inherited Method under the applicable inheritance and lookup relation; that availability does not copy the definition or make the child its owner. Whether a same-named Method replaces an inherited one, how an implementation is selected, and when overriding is valid depend on the shared lookup and compatibility contracts. The current role declarations do not settle those rules.

A Method Type may itself own Methods where the model declares that relation. Ownership is a semantic relation, not a restriction that Methods can be owned only by Capsules.

## Callable contract

A Method contract relates its owner to named positions in two ordered groups: influencing and influenced. These are roles of positions in one call, not permanent categories of a Type or Variable. Influencing positions describe values or Types on which the call's behavior may depend; influenced positions describe positions through which the call may provide or affect information. The Method and participating Type contracts determine the actual read, write, and result guarantees. The group labels alone do not establish that an influenced position is fresh or write-only, or prescribe allocation, reference passing, aliasing, mutation, storage, or return representation.

The Method contract names a receiver Type and the Types accepted at its positions. A Type's own contract determines what each position means. Type-level arguments, where a signature accepts them, remain distinct from runtime values. The distinction matters when assessing compatibility: matching the number and names of positions does not by itself prove that two signatures have the same effects or observations.

The direction and use of each position matter when determining signature compatibility. A narrower Type is not automatically compatible merely because it relates to a broader Type or satisfies an Abstraction. In particular, an influenced position does not by its name alone guarantee a fresh, write-only result. Result compatibility depends on what the caller and callee can observe under the complete call contract. [Type Abstraction](../type-abstraction/type-abstraction.md#result-position-compatibility) records why a universal variance rule is still open.

The shared Method protocol currently establishes Method's Type role and receiver relation. Its collection surface exposes Methods, but the protocol does not yet encode the full structure of signature positions or their compatibility rules. These are explicit modeling gaps, not guarantees to infer from a particular Compiler or target.

## Definition, call, and execution

A Method definition, a call occurrence, and an execution of that call are different entities. The definition has Type identity. A call refers to a Method under a receiver and call contract. An execution may have an activation and local state; activation identity and lifetime belong to runtime and memory domains.

Whether a source declaration has executable body content is a realization concern, not a second Method identity. A body-less Method may state a required contract, or its implementation may be supplied by an external realization. The shared Method contract does not define a body value or a universal MethodBody query. Absence of an implementation is not itself an error when the Method is a requirement; whether a concrete call has an implementation is a Compiler and target concern.

A Method contract does not prescribe direct or indirect dispatch, inlining, scheduling, storage, reclamation, a foreign calling convention, or a linker protocol. Compiler, target, runtime, and memory contracts own those realizations.

## Relationship to Abstraction and Variable

An Abstraction may require Method contracts. A Method definition can satisfy such a requirement when the applicable owner and signature relations hold. Method ownership and Abstraction satisfaction are distinct relations; the Method role does not itself assert that it satisfies a particular Abstraction.

A Variable Type can name a Type contract for a variable position. The Method's signature position identifies that contract; the declaration of a variable position, its local name, and any runtime binding or reference are separate concerns. Method does not own Variable identity, instance identity, or the relation between multiple runtime references.

## Open contract questions

The shared role declarations do not settle complete signature representation, compatibility for influencing and influenced positions, lookup across inherited Methods, replacement/override rules, or result-position variance. They also do not settle whether one runtime reference may occupy both groups in one call, or what aliasing and mutation guarantees follow. For example, a Close operation may read a Socket's configuration and change whether that same referent is open. Calling this one reference in both groups is different from defining an atomic read-modify-write operation; a dedicated Method can own the latter without deciding how all signatures treat aliasing. These questions require shared contracts before they can be treated as universal Type Method guarantees.

### Earlier lookup decisions that are not current guarantees

An earlier Khayyam guide specified that a Method declared directly for a receiver Type takes precedence over a same-named inherited Method; otherwise lookup follows the declared parent relation. It also said that the inherited Method keeps its defining Type as owner while a call through a child uses the child receiver. For an Abstraction-typed receiver, that guide described resolution through the satisfying Type's available Methods. The same guide argued that dynamic dispatch could be reduced to compile-time selection because the candidate Types and implementations were already declared, with runtime selection within that set treated as execution rather than structural change.

These statements preserve the earlier language-design decisions and rationale. The current shared role contracts do not encode them: lookup, replacement, dispatch selection, and the proposed reducibility conclusion remain open. A compiler or code generator must not rely on them as shared guarantees until their owning contracts adopt them.
