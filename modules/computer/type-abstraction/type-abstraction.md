# Type Abstraction

## Abstract

An Abstraction is a Type role that states a behavioral contract other Types may satisfy. It identifies required behavior without owning the state or executable implementation that fulfills it. Required Methods are independently identified Type declarations, not implementation bodies embedded in the Abstraction.

## Contract and satisfaction

An Abstraction contract is a named behavioral surface. It may be composed with other Abstraction contracts; composition accumulates requirements. Composition is distinct from Type inheritance: one relates contracts, while the other relates Type identities and inherited structure.

A Type satisfies an Abstraction when it meets that contract under the applicable conformance relation. The relation may be structural or explicitly declared according to the system that realizes it. Satisfaction does not merge the identities of the Abstraction and the Type, nor the identities of two Types that satisfy the same Abstraction. A contract may accept either Type through the Abstraction relation without making those Types identical or universally interchangeable.

When Abstraction `B` composes Abstraction `A`, `B` adds requirements to the contract described by `A`. A Type that satisfies `B` can be used at a position requiring `A` when its available Methods satisfy `A`'s requirements and the applicable signature-compatibility rules. This is contract-based substitutability: it does not declare `B` a parent Type of `A`, transfer Type identity, or make every Type relation a subtype relation.

The contract and the behavior that fulfills it have separate ownership. An Abstraction describes what behavior is required. A conforming Type supplies that behavior through Methods it owns or inherits where the applicable Type rules allow. An executable default owned by the Abstraction would blur the boundary between required behavior and the Type responsible for providing it.

A contract can describe a concept at a level that leaves some realization choices open. For example, a duration contract may state the behavior of a time span while concrete Types choose their unit; a signed-number contract may state behavior without choosing a bit width. This is a modeling choice, not a rule that every Abstraction must omit all units or precision. The declared contract determines which distinctions are required, and the conformance relation determines whether a more specific realization satisfies it.

The exact signature compatibility, identity relations, and conformance checks belong to the Type model and its realization. A language-specific restriction on which Types can appear in a signature is not, by itself, the definition of the Abstraction role.

## Khayyam realization

Khayyam expresses an Abstraction with `tp Name ab { ... }`. Its Method declarations, composition form, structural satisfaction, and language-specific limits are described in [Abstraction in Khayyam](../khayyam/abstraction/abstraction.md).
