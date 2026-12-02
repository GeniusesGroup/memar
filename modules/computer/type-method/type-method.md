---
Title: "Type Method"
---
# Type Method

## Abstract

A Method is an identity-bearing Type role for callable behavior. Its shared role contract and collection contract are declared in [method.kh](protocol/method.kh) and [methods.kh](protocol/methods.kh).

## Method identity and ownership

A Method definition has its own Type identity. Its receiver relation identifies the Type that owns the callable behavior. The Method Type and receiver Type remain distinct identities. Reaching a Method through a related Type does not transfer the Method definition or merge either Type's identity.

A Method has one definition owner. A child Type may expose an inherited Method under the applicable inheritance and lookup relation; that availability does not copy the definition. Whether an inherited Method can be replaced, how a same-named Method is selected, and whether a method is overridden are separate lookup and compatibility questions.

## Callable contract

A Method contract relates an owner to named signature positions in two ordered groups: influencing positions and influenced positions. These are roles of positions in one callable contract, not permanent categories of a Type or Variable. A position's declared Type constrains the contract; the position role alone does not specify how a value is created, passed, referenced, stored, or returned.

The meaning of a position's Type comes from the Type contract it names. Type-level arguments, where a contract admits them, remain distinct from runtime values. Signature compatibility must account for the direction and use of each position; a narrower Type is not automatically compatible merely because it relates to a broader Type or satisfies an Abstraction.

The shared Method protocol currently states that Method is a Type role and exposes its receiver relation. The shared Method collection provides an ordered collection surface. It does not yet encode the complete structure of signature positions or their compatibility rules. Those are explicit modeling gaps, not guarantees to infer from one compiler or target.

## Definition, call, and execution

A Method definition, an occurrence that calls it, and an execution of that call are different entities. The definition has Type identity. The call refers to a Method under a receiver and call contract. An execution may have an activation and local state, whose identity and lifetime belong to runtime and memory domains.

A Method contract does not prescribe direct versus indirect dispatch, inlining, scheduling, storage, or reclamation. Compiler and target contracts own those realizations. A callable contract also does not, by itself, define a foreign calling convention or linker protocol.

## Relationship to Abstraction

An Abstraction may require Method contracts. A Method definition can satisfy such a requirement when the applicable owner and signature relations hold. Method ownership and Abstraction satisfaction are distinct relations; the Method role does not itself assert that a Method satisfies any particular Abstraction.

## Open contract questions

The shared role declarations do not settle full signature representation, compatibility for influencing and influenced positions, lookup across inherited Methods, replacement/override rules, or result-position variance. These require a shared contract before they can be treated as universal Type Method guarantees.
