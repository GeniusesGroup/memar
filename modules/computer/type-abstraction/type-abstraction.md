---
Title: "Type Abstraction"
---
# Type Abstraction

## Abstract

An Abstraction is a Type role that states a contract other Types may satisfy. It describes required behavior without owning the state or executable implementation that fulfills that behavior. The required Methods are independently identified Type declarations; they are not implementation bodies embedded in the Abstraction.

## Contract and satisfaction

An Abstraction's requirements have their own Type identities and may be composed with other Abstractions. Composition adds requirements; it is not the same relation as Type inheritance. A Type satisfies an Abstraction when it meets the Abstraction's contract under the applicable conformance rules. A Type may satisfy more than one Abstraction, and each conformance judgment is against that Abstraction's own contract.

Satisfaction is distinct from Type inheritance. Inheritance relates a child Type to a declared parent Type; conformance relates a Type to an Abstraction whose contract it meets. Neither relation merges the identities of the Types involved. Two Types that satisfy the same Abstraction do not thereby become interchangeable where a contract requires one concrete Type identity.

An Abstraction states what behavior is required, not a default behavior to route implicitly to each conforming Type. Default implementations would mix specification with behavior ownership. A conforming Type supplies the required Methods through its own explicit declarations or inherited behavior.

An Abstraction's signatures remain at the contract level. Which argument and result Types preserve that boundary is a responsibility of the Abstraction contract and the language realization; a realization-specific restriction is not the definition of the Abstraction role.

The precise signature compatibility and conformance checks are defined by the Type system and its realization. This module does not turn one syntax form or compiler check into the general definition of an Abstraction.

## Khayyam realization

Khayyam expresses an Abstraction with `tp Name ab { ... }`. Its composition and Method declaration forms are described in [Abstraction in Khayyam](../khayyam/abstraction/abstraction.md).
