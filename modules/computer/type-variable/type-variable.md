---
Title: "Variable"
---
# Variable

## Abstract

A Variable is an identified, typed participant through which a program names and accesses an instance. Its declaration, runtime identity, local name, declared value Type, and reference target are distinct facts. Khayyam's `vr` syntax realizes Variable declarations; the meaning of Variable identity and ownership belongs to this domain.

## Overview

A Variable declaration describes a named role and a declared-value Type. A runtime Variable is one identified occurrence of that declaration. The declaration Type and the value Type are different identities, and neither is the identity of the runtime Variable or its referent.

## Variable as logical reference

A Variable is not the storage location or encoded bytes of its value. It is the domain-level reference through which a named program role reaches an instance. Storage layout and encoded representation belong to Memory and the value Type's codec. The relation from a Variable to its referent, target lookup, and any replacement of that target belong to Memory/Reference and the authority of the owning Type. The Variable's identity does not by itself grant permission to rebind it.

## Definition and runtime identities

The model distinguishes four identities that source syntax can make easy to conflate:

| Identity | Meaning | Current contract |
| --- | --- | --- |
| Type identity | A Type definition | `Type_Identifier` identifies the definition. |
| Variable declaration identity | A definition-time Variable declaration | `Variable_Declaration` is a Type and has its own `Type_Identifier`. Its `Quiddity.Name` is the declared local name. |
| Declared-value Type identity | The Type of the value the declaration describes | `GetDeclaredValueTypeIdentifier` returns this separate `Type_Identifier`; it is not the declaration's identity. |
| Runtime Variable identity | A runtime Variable occurrence | `Variable_Identifier` identifies the Variable occurrence; the Variable also carries its declaration Type identity. |

The local name is not a stable Type identity, and a Type identity is not an instance identity. Two declarations that describe values of the same Type have distinct declaration identities. Runtime Variables created from the same declaration have distinct `Variable_Identifier` values.

## Variable declaration and Variable

`Variable_Declaration` is the definition-time contract. It inherits `Type`, so a declaration has a Type identity and the naming supplied through the Type model; it separately names the Type of its declared value. This makes a Variable declaration a Type-level concept without making every runtime `vr` occurrence a new Type definition.

The existing `Types.GetByID` boundary resolves Type definitions. Under this model, a Variable declaration's `Type_Identifier` resolves the declaration Type; `GetDeclaredValueTypeIdentifier` names another Type whose identifier is resolved separately. Lookup identifies definitions and does not construct either runtime value. Runtime Variables are not members of a global Type or Variables registry by virtue of their `Variable_Identifier`.

`Variable` is the runtime occurrence. It composes `Variable_Declaration`, `Container_Element`, and `Observer_Variable_Identifier`. Thus it carries the declaration's Type identity and the distinct identity of this runtime Variable. A declaration can have multiple runtime occurrences, for example two capsule members declared with the same value Type.

The word *binding* can refer to the association between a source name and the Variable identity, or to the association between a Variable and its referent. Those are different relationships. This domain identifies the Variable; it does not define storage, referent lookup, reference replacement, or permission to replace a reference. Those relations belong to Memory/Reference and to the policy of the owning Type. An organization may require a fresh Variable identity for an immutable update or preserve a binding identity for its lifetime; this protocol does not choose between those policies.

## Value presence and default use

Value presence is a property of a Variable declaration, not of the place where the declaration appears. A method-local Variable, a parameter, and a Capsule member can each permit or require a value. An Optional declaration permits its Variable to remain without a value; a read that is not proven to have a value is rejected by the applicable semantic analysis or guarded by an explicit presence check. This rule can be checked before runtime and does not depend on `Fields` membership.

The declared-value Type and the Variable declaration have separate default responsibilities. A declared-value Type may provide a value of its own Type through [`Type_DefaultValue[T]`](../type-abstraction/protocol/default-value.kh); that capability does not silently initialize every Variable of that Type. An explicitly supplied initial value is used first. If it is absent and the declaration opts into its declared-value Type's default, that Type must provide [`Type_DefaultValue[T]`](../type-abstraction/protocol/default-value.kh) or the declaration is invalid. If no default is selected, Optional permits absence and each read requires a proven presence; a required Variable must be definitely initialized before a read or before a Capsule instance is accepted. Semantic analysis can check method-local Variables across control-flow paths, while Capsule construction checks member values. A selected default resolves initialization only; Optional still permits the Variable to be without a value later, subject to use-time presence checks.

The default-use choice belongs to the Variable declaration because two declarations of the same value Type can make different choices. A custom per-Variable default expression is a separate initialization source and needs an expression contract; the current Variable contract only selects the declared-value Type's [`Type_DefaultValue[T]`](../type-abstraction/protocol/default-value.kh) capability.

## Collections and ownership

The Field domain owns the collection views in which Variable declarations and runtime Variables participate. See [Field → Two collection views](../field/field.md#two-collection-views) for their membership and traversal contract.

Variable does not own a global `Variables` registry. A Capsule Type owns its declarations; a Capsule instance or method activation owns its runtime Variables; Memory/Reference owns resolution of Variable references. A registry would need a demonstrated lifecycle and lookup responsibility independent of those owners before it belongs in a separate `Variables` collection domain.

## Responsibility boundary

| Concern | Owner |
| --- | --- |
| Variable declaration Type identity and declared-value Type | Variable declaration / Type |
| Runtime Variable identity | Variable |
| Optional presence and default-use choice | Variable declaration; the declared-value Type may supply a default through [`Type_DefaultValue[T]`](../type-abstraction/protocol/default-value.kh) |
| Capsule declaration membership and runtime Fields views | Field domain, composed by Capsule and its instances |
| Reference target, target lookup, and reference replacement | Memory/Reference and the owning policy |
| Access to Capsule Type members | The owning Capsule Type and its access policy |
| Schema cardinality and exclusion | Field schema policies on Variable declarations |
| Collection occurrence multiplicity | Field_Cardinality counts collection members; the value Type/codec owns internal length |

## Runtime integration boundaries

- Memory/Reference and the language runtime define whether `Variable_Identifier` follows an immutable Variable value or a binding that outlives referent changes.
- The Field domain owns the membership and traversal views; see [Field → Two collection views](../field/field.md#two-collection-views) for their shared iterator contract and realization boundary.
- The Field realization enforces the schema cardinality range; value-internal length remains a separate measure.
- The runtime defines the identity and lifecycle of method-local Variables across repeated activations.

## Khayyam realization

The language's declaration syntax and its rules for scope, initialization, explicit typing, and assignment are stated by [Khayyam](../khayyam/khayyam.md#variable). They are one realization of this domain's Variable contract, not the definition of the Variable concept itself.
