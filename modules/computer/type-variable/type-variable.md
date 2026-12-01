---
Title: "Type Variable"
---
# Type Variable

## Abstract

A Variable is a Type role for a named contract through which a program identifies and accesses an instance. A Variable Type has its own Type identity and may inherit the structure and callable methods of a parent Type. It is not a runtime binding, memory location, reference target, or encoded value.

## Overview

Khayyam realizes this role with a Type declaration such as:

```khayyam
tp left vr { URI }
tp right vr { URI }
```

`left` and `right` are independent Type identities with the inherited `URI` contract. Their names are Type-level names, carried by the Type naming model ([Quiddity](../type/protocol/quiddity.kh)); they are not names minted for runtime bindings. If two declarations have the same parent and structure, they remain distinct when their Type identities differ. Conversely, importing one declaration into many contexts preserves its identity, as with a shared `Task_Identifier` Type.

The Variable concept itself builds on the general Type contract through the Abstraction declared in [`variable-declaration.kh`](protocol/variable-declaration.kh): `Variable` composes `Type`. This contract-level extension makes Type identity part of the Variable concept; it is distinct from a Khayyam `vr` declaration, which defines a child Type with an explicit parent and its own `Type_Identifier`.

The parent relation gives a child Type access to its parent's declared structure and callable method set. The child's identity is not replaced by the parent's identity, and methods remain owned by the Type where they were declared. Where a contract names an Abstraction, any Type satisfying that Abstraction may be used under the Abstraction-conformance rules. Type inheritance and Abstraction conformance are separate relations; neither makes distinct Type identities equal. Khayyam specifies these relations in [Inheritance](../khayyam/inheritance/inheritance.md).

## Type, instance, reference, binding and membership

| Concept | Meaning | Owner |
| --- | --- | --- |
| Type identity | The stable identity of one Type definition, including a Variable Type or its parent | Type domain; addressed by `Type_Identifier` |
| Instance identity | The identity of one value conforming to a Type | The value's runtime/owning domain; distinct from `Type_Identifier` |
| Runtime reference identity | The identity of one runtime `Variable_Reference` occurrence | Memory/Reference; addressed by `Variable_Identifier`, distinct from the referenced instance and its Type |
| Binding identity | The identity of a source-name-to-reference association, if a runtime models one | Scope/runtime or Memory/Reference; not intrinsic to the Variable Type or its `Variable_Identifier` |
| Capsule membership | The relation declaring a Variable Type as a member of a Capsule Type | Field/Capsule schema relation; it introduces no Field or slot identity |

`Type_Identifier` identifies a Type definition. `Types.GetByID` resolves that definition; it does not resolve an instance, runtime reference, source binding, referent, or Capsule membership. Whether a binding remains stable while its reference target changes is a Memory/Reference and runtime contract. This Type role does not own `Variable_Identifier`.

## Membership in Fields

A Capsule schema may refer to Variable Types declared independently:

```khayyam
tp left vr { URI }
tp right vr { URI }

tp Pair cp {
    left
    right
}
```

The two member declarations use distinct Type identities even though both inherit from `URI`. A reusable Variable Type can appear in many Capsule schemas when the model intends the same Type identity to recur. `Fields` is the collection view over these memberships, not a value Type and not a unique lookup by parent Type. Its definition-time view refers to Variable Types; any runtime view over values or references is a different realization of membership and identity. The [Field module](../field/field.md) owns this membership collection contract; the Variable module defines the Type role its elements reference.

There is no independent `Field` entity in this contract. A member's identity is its Variable Type identity; `Container_ElementIndex` is an iteration position, not an identity. A runtime system may represent a member location or reference separately, but that does not add a domain-level Field identity.

## Framework policies

Optional presence and default-use selection are policies of a Variable Type, not runtime-variable methods and not Capsule-only rules. The same Variable Type policy applies whether its declaration is used as a Capsule member, a method parameter, or a local Type declaration. Khayyam has no `IsOptional` method requirement or policy syntax; a framework or static analyzer reads the policy associated with the Type identity.

Optionality means the applicable contract permits a value to be absent. It does not prescribe an absence sentinel or a runtime representation. A read is valid only when the analysis can establish presence or the code follows the owning presence-check contract. A required value must be supplied before use; if analysis cannot prove that, it reports the use as invalid. This applies to method-local and parameter contracts as well as Capsule membership.

Default selection answers how an initial value is obtained when a caller does not provide one. The selection belongs to the Variable Type policy, because two Variable Types that inherit the same parent may choose differently. The value provider belongs to the inherited/value Type contract. If a default is selected but that Type supplies no compatible default, the Variable Type definition is invalid. If no default is selected, a required value must be supplied by the applicable initialization operation before a read; selecting a default does not mean the Variable remains present forever or define later reference replacement.

Authorization is also a framework policy, not a Khayyam keyword or an `IsAuthorized` method required on each runtime reference. It identifies the protected Type or operation, the caller, the permitted action, and the enforcement point. A Variable Type may have a use policy distinct from its parent Type while inheriting that Type's structure and methods; authorization for an inherited operation follows the policy that owns that operation and the policy governing the use. The [Authorization domain](../authorization/authorization.md) owns the generic authorization contract.

These policies are attached and enforced through framework-owned Type metadata and analysis. They do not add declaration forms, alter `Type_Identifier`, construct runtime instances, or settle runtime reference initialization. Their storage and enforcement phases belong to the applicable policy and analysis domains.

## Runtime boundary

This domain defines the Type role and its identity. It does not define instance construction, reference initialization, target lookup, rebinding, storage, activation stacks, scheduling, or memory reclamation. Those concerns belong to runtime and Memory/Reference contracts. A companion such as `name.runtime.kh` may bind a Type declaration to a particular realization without adding runtime mechanics to the primary Type declaration. No universal GC, stack, or heap strategy follows from the Variable Type role.

## Responsibility boundary

| Concern | Owner |
| --- | --- |
| Variable Type identity, parent relation, and declared contract | Type / Variable Type role |
| Type-definition lookup by `Type_Identifier` | Type domain and `Types` service |
| Capsule member declarations and `Fields` iteration | Field/Capsule schema contract |
| Instance creation and instance identity | Runtime / applicable value owner |
| Binding, reference identity, target resolution, and replacement | Scope/runtime and Memory/Reference |
| Optional, default-use, and authorization policy | Framework policy domains and static analysis |
| Storage layout and encoded representation | Runtime, Memory, and the value Type's Codec |
