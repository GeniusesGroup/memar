# Polymorphism and Type Abstraction

## Abstract

This document distinguishes behavioral substitution through Abstraction from a parameterized contract's relation between Type positions. It does not use the language's current implementation as proof of a general type-theoretic result. Shared Type concepts belong to [Type](../type/type.md), and the role contract belongs to [Type Abstraction](./type-abstraction.md).

## Polymorphism through a behavioral contract

Polymorphism lets one piece of code work with distinct Types through a contract that it can rely on. An Abstraction is such a contract: it states required behavior while each satisfying Type retains its own Type identity. A Method position typed by an Abstraction depends on that behavior contract, rather than naming one concrete Type.

This relation is distinct from Type inheritance. Inheritance relates a child Type to a declared parent and makes the parent's contract available according to the [Variable Type](../type-variable/type-variable.md) model. Abstraction satisfaction relates a Type to a behavioral contract. A child may satisfy an Abstraction through inherited Methods, while both the child and parent remain separately identified.

## Abstraction composition

An Abstraction may include other Abstractions. The composed contract accumulates their requirements. A Type satisfying the composed contract can be used where an included contract is required, subject to the applicable Method-signature compatibility rules. Composition does not transfer an implementation or merge Type identities.

## Parameterized contracts

A parameterized Abstraction can relate several positions to one selected Type. If a contract uses the same parameter in two positions, both refer to the same Type selected for that use. This is a same-Type relation; it is not the same as accepting any Type that satisfies an Abstraction.

Parameterized contracts do not by themselves define a general-purpose generic system. They do not create a new Type definition, Type_Identifier, runtime value, or instance. The shared contracts that use this relation are declared in [assignment.kh](protocol/assignment.kh), [default-value.kh](protocol/default-value.kh), and [assignment-default-value.kh](protocol/assignment-default-value.kh).

## Generic syntax and generic capability

Syntax for type parameters is one way a language can express type relations, but a relation may be useful without a general parameter syntax. Conversely, similar-looking syntax does not establish that two systems support the same relations. A behavioral Abstraction position admits Types by conformance; a parameterized position relates occurrences to one selected Type. Neither relation entails the other.

This distinction also limits what may be inferred from a parameter. For example, a parameter that relates the element Type in a collection does not automatically model a collection's cardinality, encoded size, or a value's character count. Those are distinct domain concerns and need their own contracts.

## Type parameters and other compile-time facts

A parameter that selects a Type and a compile-time fact such as a matrix dimension are different kinds of information. A Type parameter is meaningful when the contract relates positions by the selected Type. A dimension, layout constraint, optimization hint, or unit compatibility fact does not become Type identity merely because some languages encode such facts as type arguments. Its owner follows the domain meaning and the contract that must check it.

The distinction does not decide whether a future language feature should express such facts. It prevents a generic parameter from being treated as a universal place to store every compile-time property. The [Type](../type/type.md) model owns the boundary between Type identity, contract, and implementation representation.

## Other polymorphism mechanisms

Overloading, implicit coercion, row polymorphism, and runtime inspection of a concrete Type are separate mechanisms. Abstraction satisfaction does not imply that a language supports or rejects any of them. Their admissibility and behavior require an explicit language or compiler contract; no conclusion follows merely from having Abstractions.

Likewise, dispatch is not selected by the Abstraction identity itself. The Abstraction states the contract; Method lookup, call resolution, and execution are owned by the [Compiler](../compiler/compiler.md), Method, and target/runtime contracts.

## Relationship to parametric polymorphism

Whether structural or behavioral conformance can be encoded by a parametric type system depends on the formal rules and operational assumptions being compared. Tang and colleagues study encodings for specific record and variant systems ([OOPSLA 2023](https://doi.org/10.1145/3622836)). That result does not establish equivalence for Khayyam or for this Type model without showing that their assumptions and rules correspond.

No equivalence between Abstraction satisfaction and full parametric polymorphism is asserted here. The supported claims are the two relations described above: behavioral conformance and a bounded same-Type relation across parameterized positions.

## Domain-specific containers

A generic storage mechanism and a domain collection contract answer different questions. Reusable storage can provide traversal or representation; the domain contract states what its members mean and which operations preserve their relationships. This ownership question is discussed in [Type → Generics and Ownership Ambiguity](../type/type.md#generics-and-ownership-ambiguity). The particular element and membership contract belongs to the domain that defines the collection.

## Result-position compatibility

A narrower result Type is not automatically substitutable for a wider declared result merely because it satisfies a related Abstraction. Compatibility depends on the full call contract, including whether the result position is newly produced, may be observed before the call, or can alter a value already held by the caller. The current shared Method contract does not settle those conditions; see [Type Method](../type-method/type-method.md#signature-compatibility-and-lookup). A target's acceptance of one case does not establish a universal result-compatibility rule.
