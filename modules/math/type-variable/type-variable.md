---
Title: "Type Variable"
---
# Type Variable

## Abstract

A Variable Type is an identity-bearing Type that names a variable contract and relates it to one parent Type. Its shared role contract is declared in [variable.kh](protocol/variable.kh).

## Type relation

The Variable role composes the shared [Type](../type/protocol/type.kh) contract and the Variable-specific parent query in [variable.kh](protocol/variable.kh). A Variable Type exposes the identity of its one declared immediate parent through the existing [Type_Identifier](../type/protocol/identifier.kh) type. This is distinct from Type classification and Abstraction conformance.

A Variable Type keeps its own Type identity and does not inherit the parent's identity. In Khayyam, the concrete `vr` declaration supplies the child-parent relation; the language's inheritance relation makes the parent's declared structure and callable Methods available through the child. The Variable role contract describes that parent relation without duplicating or implementing the parent's Methods.

The `Variable` contract composes [`Variable_Accessor`](protocol/accessor.kh) with `Type` and the parent query, so value reading is part of the Variable abstraction. Optionality and assignment remain separate capabilities: [`Optional`](protocol/optional.kh) and [`Variable_Assignment`](protocol/assignment.kh) extend `Variable`, so those policies are not required by every Variable.

Two Variable Types may share a parent and still remain distinct Types. Reuse of one Variable Type declaration across multiple owning Types preserves the identity of that single definition. The Type name describes the definition; [Type_Identifier](../type/protocol/identifier.kh) identifies it, and [Get_Type](../type/services/get-type/protocol/get-type.kh) resolves that definition by its identifier.

Inheritance expresses a Type relation. Structural conformance, behavioral substitution, value creation, and identity transfer are separate relations; the Type Variable contract makes no claim that one follows from another.

## Variable Type collections

[Variables](protocol/variables.kh) defines the contract for a collection of Variable Type definitions supplied to a use. `GetVariable` selects a definition in that collection by its `Type_Identifier` and returns it under the shared `Variable` contract, or reports an error. The collection does not register definitions or act as a global catalog; general Type admission and lookup remain in the Type domain. It contains Type definitions, not runtime values, bindings, or references.

## Definition and runtime boundary

A Type definition identifies a contract and parent relation. A binding names a value, a runtime value conforms to a Type, and a reference reaches a referent; these are separate concepts and relations. The Variable Type role does not create an instance, choose a binding identity, initialize a value, or define storage and reclamation.

Initialization and reference behavior belong to the respective construction, runtime, scope, and Memory/Reference contracts. The Variable Type role does not impose a stack, heap, garbage-collection, or aliasing strategy.

The current `Variable_Accessor.Get` and `Variable_Assignment.Set` protocols accept or return a Variable Type whose parent is the general `Type` contract. They do not express that the payload's Type must equal the receiver Variable Type's parent. `Get__ParentTypeIdentifier` exposes the declared relation but does not enforce it for either operation. Parent-dependent read/write typing remains unresolved; these signatures must not be treated as that guarantee.

## Policy boundary

Optionality belongs to the Variable Type identity, not to its parent value Type: two Variable Types with the same parent can have different absence policies. [Optional](protocol/optional.kh) is a separately inspectable contract whose AllowsValueAbsence Method sets the requirement. A concrete vr carries that slot policy only when that exact Variable Type supplies the Method required by Optional; a same-named Method inherited from its parent or supplied by an unrelated Type does not make the slot optional. This is a domain-validity rule, not a kind-specific check in the Khayyam frontend. Optional does not prescribe whether absence is represented by Null, an empty Container, or another realization. Type-use and operation authorization remain independent policies; they are not Optionality.

A default is specific to one Variable Type identity. The vr definition declares it by defining GetDefaultValue directly on that exact Variable Type, with the result Type equal to its declared parent Type. A same-named Method inherited from another Type is not that Variable Type's default; without its own declaration, the Variable Type has no default. Khayyam's existing direct Type-reference Method signature expresses this parent relation without a generic Type parameter or a Type-wide default property. Variable_Assignment_DefaultValue.SetDefaultValue names an assignment operation; its current signature does not link it to a particular Variable Type's default or binding and does not guarantee default discovery or application. Required-value validation is an initialization condition: the initialization owner accepts a required Variable Type only when an initial value or that exact Type's default is available. The runtime's uninitialized-read refusal applies later, at access time.

## Responsibility boundary

| Concern | Owner |
| --- | --- |
| Variable Type role and parent relation | Type and Type Variable |
| Type identity and lookup | Type and Types |
| Collection of Variable Type definitions | Type Variable (`Variables`) |
| Runtime value identity and encoding | Runtime and the value-owning Type |
| Binding and activation | Scope and runtime |
| Indirect access and initialization | Memory/Reference and construction |
| Optionality and a Variable Type's default | Type Variable |
| Type-use and operation authorization | Type or the operation's domain |
