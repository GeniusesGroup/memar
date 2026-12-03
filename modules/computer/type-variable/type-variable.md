---
Title: "Type Variable"
---
# Type Variable

## Abstract

A Variable Type is an identity-bearing Type that names a variable contract and relates it to one parent Type. Its shared role contract is declared in [variable.kh](protocol/variable.kh).

## Type relation

The Variable role composes the shared [Type](../type/protocol/type.kh) contract. A Variable Type has its own Type identity; it does not inherit the parent's identity. Its declared parent relation makes the parent's contract available under the applicable inheritance model.

Two Variable Types may share a parent and still remain distinct Types. Reuse of one Variable Type declaration across multiple owning Types preserves the identity of that single definition. The Type name describes the definition; [Type_Identifier](../type/protocol/identifier.kh) identifies it, and [Types.GetByID](../types/protocol/types.kh) resolves that definition by its identifier.

Inheritance expresses a Type relation. It does not, by itself, mean structural conformance, behavioral substitution, value creation, or identity transfer. [Type](../type/type.md) and [Type Abstraction](../type-abstraction/type-abstraction.md) own those distinct relations.

## Definition and runtime boundary

A Type definition is not an instance value. A binding that names a value, a runtime value that conforms to a Type, and a reference used to reach a referent are separate concepts and relations. The Variable Type role does not create an instance, choose a binding identity, initialize a value, or define storage and reclamation.

Initialization and reference behavior belong to the respective construction, runtime, scope, and Memory/Reference contracts. The Variable Type role does not impose a stack, heap, garbage-collection, or aliasing strategy.

## Policy boundary

Optional value presence, default selection, and authorization are policies with their own meanings and owners. [Type_Value_Optional](../type/protocol/type-value-optional.kh) states whether a Type permits its value to be absent. A policy may be checked against a Variable Type in any context where that Type is used; it is not limited to one kind of containing Type. The Variable Type role does not choose a representation for absence, define when a default is selected, or decide which actor may use a value or operation.

## Responsibility boundary

| Concern | Owner |
| --- | --- |
| Variable Type role and parent relation | Type and Type Variable |
| Type identity and lookup | Type and Types |
| Runtime value identity and encoding | Runtime and the value-owning Type |
| Binding and activation | Scope and runtime |
| Indirect access and initialization | Memory/Reference and construction |
| Optionality, defaults, and authorization | Their policy domains |
