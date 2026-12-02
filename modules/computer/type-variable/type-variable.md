---
Title: "Type Variable"
---
# Type Variable

## Abstract

A Variable Type is a Type definition used to name a variable contract. It has its own Type identity and explicitly inherits a parent Type's contract. The shared role contract is declared in [variable.kh](protocol/variable.kh); Khayyam's `vr` source role is indexed in the [language guide](../khayyam/khayyam.md).

## Overview

The Variable role composes the shared [Type](../type/protocol/type.kh) contract. This makes the Variable role a Type-level contract; it does not give every Variable Type a common parent named Variable. Each `vr` declaration names its own Type and its explicit parent. The child keeps its own identity while inheriting the parent's declared structure and Methods.

For example, two independently named `vr` Types may both inherit `URI`. They have distinct Type identities even though they share a parent. A Variable Type used by multiple owning Types retains the identity of its one definition. The Type name and its [Type_Identifier](../type/protocol/identifier.kh) identify the definition; the parent's identifier remains separate. [Types.GetByID](../types/protocol/types.kh) looks up a Type definition by that identity.

A value conforming to either child Type is a runtime value, not the Type definition. A source binding that names such a value is another relation owned by scope and runtime. A reference, when needed to access a runtime referent indirectly, belongs to Memory/Reference. Neither the source declaration nor its collection position creates a runtime identity.

## Membership

Membership in a collection does not create a new Type identity or turn a Variable Type into the collection's schema. The collection's own contract determines which Types may be members and what membership means. Independently declared Variable Types remain distinct even when they inherit the same parent.

## Framework policies

A framework may associate optional-presence, default-selection, or authorization policies with a Variable Type. The policies can apply wherever that Type is used, including a Field member, a Method signature, or a local declaration. Their representation and enforcement belong to the corresponding policy and analysis domains.

Optionality states whether a value may be absent under the applicable contract. A default states how an initial value is selected when no value is supplied. Authorization states which actor may use a Type or operation and where that decision is enforced. These remain separate questions; this role does not prescribe how an absent value is represented, who constructs an instance, or how access is checked.

## Runtime boundary

This domain defines the Variable Type role and the parent relation declared by each Variable Type. Instance creation, binding, reference sharing or replacement, activation, storage, scheduling, and reclamation belong to their value, runtime, scope, and Memory/Reference owners. The Variable role does not impose a stack, heap, or garbage-collection strategy.

## Responsibility boundary

| Concern | Owner |
| --- | --- |
| Variable Type role and declared parent relation | Type and Type Variable |
| Type definition identity and lookup | Type and Types |
| Field role and Fields collection contract | Type Field and the owning Type |
| Runtime value identity and encoding | Runtime and the value-owning Type |
| Binding and activation | Scope and runtime |
| Indirect access and initialization | Memory/Reference |
| Optional, default, and authorization policies | Their framework policy domains |
