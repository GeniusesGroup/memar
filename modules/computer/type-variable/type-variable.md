---
Title: "Type Variable"
---
# Type Variable

## Abstract

A Variable Type is a Type definition with its own Type identity and a declared parent Type. The Type Variable domain owns the shared Variable Type contract; Khayyam owns its source role, linked from the [Khayyam guide](../khayyam/khayyam.md).

## Variable Type identity

The Variable role contract is declared in [variable.kh](protocol/variable.kh). It composes the shared Type contract. There is one Type-level concept here: a Variable Type. A source declaration in the `vr` role defines such a Type with an explicit parent; it is not a runtime value or a source-name-to-value binding.

The actual declarations in [event.kh](../../process/event/protocol/event.kh) show two separately identified Variable Types with the same parent. Their parent relation provides inherited structure and callable behavior while each child retains its own Type identity. Importing one declaration in multiple contexts refers to the same Type definition; writing another declaration creates another Type identity even when the parent is the same. The human-facing Type name belongs to Type identity and the [Type Details](../type/protocol/detail.kh) contract, not to a runtime binding.

A Variable Type's own identity and its parent's identity are different. Inheritance of structure does not merge those identities. Whether an instance of a child Type can be used where the parent or another contract is required is a substitutability question governed by the applicable Type and Abstraction contracts; it is not inferred from identity equality.

## Type, instance, binding, reference, and membership

| Identity or relation | Meaning | Owner |
| --- | --- | --- |
| Type identity | One Type definition, including a Variable Type | Type; identified through [Type_Identifier](../type/protocol/identifier.kh) |
| Instance identity | One runtime value conforming to a Type | Runtime and the value-owning domain |
| Binding | A source name associated with a value in a scope or activation | Scope and runtime |
| Reference identity | Indirect access to a runtime referent, when the memory model needs one | Memory/Reference |
| Declared membership | A Variable Type included in a schema collection | Type Field and the owning schema |
| Collection position | The element's position during iteration | The collection contract, through Container_ElementIndex |

[Type_Identifier](../type/protocol/identifier.kh) identifies a Type definition, and [Types.GetByID](../types/protocol/types.kh) resolves that definition. A persisted value uses its value encoding and reconstruction contract in addition to Type lookup.

Variable Type declarations are not runtime references. The generic Memory_Reference contract remains available to domains that need indirect access; this module does not introduce a second reference abstraction or assign a runtime identity to the source declaration.

## Fields and membership

The [Type Field module](../type-field/type-field.md) owns two collection views, not a standalone Field member entity. Declared_Fields groups Variable Type definitions at schema time; runtime Fields groups values conforming to those Types. A collection position supports traversal and does not become an independent Field identity.

The same Variable Type may be used by multiple schemas when the model deliberately refers to that one Type definition. Independently declared Variable Types with a shared parent remain distinct. Field membership does not change either Type identity.

## Type-associated framework policy

Optional presence, default selection, and authorization may be associated with a Variable Type identity by a framework. These are policy inputs for framework analysis and enforcement, not Khayyam syntax and not methods required on a runtime reference. The same declared Variable Type policy can matter in a schema, a Method signature, or a local declaration.

Optionality concerns whether the applicable contract permits absence. Default selection concerns how an initial value is obtained when a caller supplies none. Authorization concerns which actor may use a Type or operation and where that rule is enforced. These policies have separate framework owners; this Type role does not prescribe an absence representation, default provider, access-control mechanism, or runtime check.

## Runtime boundary

This domain defines Variable Type identity and the declared parent relation. Construction, initialization, reference sharing or replacement, activation identity, storage, scheduling, and reclamation belong to Runtime and Memory/Reference or to the relevant value-owning domain. No particular stack, heap, or garbage-collection strategy follows from the Variable Type role.

## Responsibility boundary

| Concern | Owner |
| --- | --- |
| Variable Type identity and parent relation | Type and Type Variable |
| Type-definition lookup | Type and Types |
| Definition-time and runtime Fields collections | Type Field and the owning schema/value domains |
| Instance creation, instance identity, and encoding | Runtime and the value-owning Type |
| Binding and activation | Scope and runtime |
| Indirect access and initialization | Memory/Reference |
| Optional, default, and authorization policies | Their framework policy domains |

