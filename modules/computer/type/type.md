---
Title: "Type"
---
# Type

## Abstract

A Type is an identified domain concept with a contract. This document owns the shared Type model. Each Type role owns its own responsibility; role-specific requirements and source forms belong to those owners.

## Introduction

### Motivation

A model needs stable identities and contracts before selecting code, storage, or language constructs. Treating an implementation shape as the concept loses distinctions when representations change or are shared.

### Type Beyond Programming Languages

Type is a modeling concept, not a property of one programming language. A language realizes Type identities and relations; it does not decide which domain concepts exist.

### Methodology

Modeling discovers concepts and their boundaries before a Type contract is chosen. See [Modeling](../../knowledge/modeling/modeling.md).

## Explanation

### How to identify a Type in the domain

A concept merits a Type when it has a responsibility and identity that domain participants can name and reason about on its own terms. Its meaning must survive changes to implementation representation. A useful question is whether the concept can be distinguished and discussed without treating it as merely an attribute of another concept.

This is a modeling decision, not an automatic consequence of a data structure, a runtime object, or a language keyword. Where a concept fails the test, keep it as an attribute, value, relation, or implementation mechanism under the concern that owns it.

### Definition of Type

A Type is a named domain concept with an explicit identity and a defined contract. The contract states what users may rely on: behavior, valid states, constraints, and relations. A Type need not prescribe how a realization stores or executes those guarantees.

#### What Is Not a Type

An attribute, an instance value, a storage mechanism, a language feature, or a runtime facility is not automatically a Type. It becomes a Type only when the model gives it an independent identity and responsibility. The [Modeling](../../knowledge/modeling/modeling.md) domain owns whether the concept is present; Type gives a retained concept its contract and identity.

### Type Identity

Type identity is nominal: distinct Type definitions remain distinct even when their structures or representations match. Identity is carried by [Type_Identifier](protocol/identifier.kh); a human-readable name describes the Type but does not replace that identifier. Type identity must remain stable when a definition is imported or realized elsewhere. [Types.GetByID](../types/protocol/types.kh) resolves the identified definition.

A Type definition, a runtime value conforming to it, a source binding to that value, and a reference to a runtime referent are separate identities and relations. The owning Type role, scope, runtime, and memory contracts state what each means.

#### Stateless Types

A concept may be fixed entirely at definition time and still deserve a Type. When instances have no distinguishing variation, the Type definition itself carries the concept's identity. Do not collapse distinct static concepts into one runtime value distinguished only by a tag or name.

The converse also matters: differences in values of one modeled concept remain instance data unless the domain identifies separate concepts. Identity is a modeling decision, not an inference from representation.

### Type vs Implementation Type

A modeled Type and an implementation representation are not the same thing. One Type may have several valid realizations, and one representation may realize several distinct Types. Realization preserves the modeled identity while providing the representation and behavior needed by its contract. Encoding and storage do not replace Type identity.

### Categories of Type

A Type may participate in different roles. A role names responsibility; it does not create inheritance, conformance, ownership, or substitutability by itself.

| Role | Owner |
| --- | --- |
| Variable Type | [Type Variable](../type-variable/type-variable.md) |
| Capsule | [Type Capsule](../type-capsule/type-capsule.md) |
| Method | [Type Method](../type-method/type-method.md) |
| Abstraction | [Type Abstraction](../type-abstraction/type-abstraction.md) |
| Scope | [Type Scope](../type-scope/type-scope.md) |

#### Type Roles and Type Inheritance

Type roles do not form a universal inheritance taxonomy. A Type inherits another Type only through an explicit parent relation. Inheritance preserves both identities and exposes the parent's contract as defined by [Type Variable](../type-variable/type-variable.md). Abstraction satisfaction is a separate relation, owned by [Type Abstraction](../type-abstraction/type-abstraction.md).

#### Capsule — Type with Owned State

Capsule's declared membership and access boundaries belong to [Type Capsule](../type-capsule/type-capsule.md). Capsule membership alone does not define a universal access policy.

#### Method — Type as Callable Behavior

Method identity, receiver ownership, signature boundaries, and inherited method availability belong to [Type Method](../type-method/type-method.md).

#### Abstraction — Type as Specification

An Abstraction's requirements, composition, satisfaction, and substitutability belong to [Type Abstraction](../type-abstraction/type-abstraction.md).

#### Scope — Type as Semantic Boundary

A Scope is a semantic boundary whose placement and use belong to [Type Scope](../type-scope/type-scope.md). A role name does not imply one universal scope hierarchy.

#### The Relationships Between Categories

A Type may relate to other Types through inheritance, conformance, ownership, method attachment, or composition. Each relation has its own meaning and owner. A relation is not another Type role merely because it connects Types.

#### Why These Type Roles?

A Type role is justified by an independent responsibility, not by the existence of a keyword. The open set of roles remains grounded in each role's own contract.

#### Type Categories vs Language Keywords

A language keyword is a way to express a concept. It does not by itself prove that the concept is a distinct Type or that two roles inherit from one another. Khayyam's source-role index is in the [language guide](../khayyam/khayyam.md).

### Type Metadata

Type identity, human-facing description, authorization, implementation intent, and resource claims are related concerns with different owners. Metadata describes a Type or a realization; it does not silently change Type identity or executable behavior.

#### Access

Type-use authorization states which caller Types may use a Type. The [Type_Use_Authorization](../authorization/protocol/type-use-authorization.eng.kh) role declares that policy, and the applicable use boundary enforces it. Capsule membership or Type identity alone does not define that policy.

#### Implementation intent

A declaration of intended Abstraction satisfaction is distinct from actual satisfaction. [Type Implements](../type-implements/implements.md) owns that tooling-facing relation.

#### Human-facing identity

Names, summaries, overviews, and other descriptions help people understand a Type; they are not its identity. The shared details surface is declared in [detail.kh](protocol/detail.kh). Human-facing content must not be duplicated as an independent string-keyed identity system.

#### Complexity claims

A resource-growth guarantee and an estimate about a particular realization are different claims. [Computational Complexity](../computational-complexity/complexity.md) owns the shared contract for such claims.

### Type and Modeling

A Type is the result of a modeling decision, not a substitute for modeling. Modeling identifies concepts, concerns, boundaries, constraints, and relations; Type gives an identified concept a contract. The [Modeling](../../knowledge/modeling/modeling.md) domain owns the discovery and decomposition method.

### Generics and Ownership Ambiguity

Reusability alone does not determine which domain owns a collection, its membership, or its policies. A generic container may provide traversal or storage behavior; the domain contract still owns what its elements and relations mean. [Type Field](../type-field/type-field.md) owns the shared Field role and Fields contract; each owning Type defines its collection's elements and membership meaning.

### The Ownership Graph

A Type that owns state defines how that state is used through its contract. Another Type does not gain the owner's behavior or policy merely by referring to or grouping it. [Type Capsule](../type-capsule/type-capsule.md) and [Type Method](../type-method/type-method.md) own their respective member and behavior relations.

### Explicit Behavior Ownership

Each Method has one definition owner. Inheritance can make that Method available through a child Type without copying its definition or changing its owner. The full contract, including the boundary between ownership and lookup, belongs to [Type Method](../type-method/type-method.md).

### Structure Is Fixed by Definition

A running system exercises structure established by its definition; an instance does not create a new Type identity or add a new declared contract. Runtime selection among already defined alternatives is execution, not Type creation. The [Runtime](../runtime/runtime.md) domain owns execution and its permitted mechanisms; this Type principle states the definition/runtime boundary.

### Type and Rules

A Type contract may include constraints on its valid states and behavior. The modeled concern that owns a constraint owns its meaning; a relational constraint is not copied to every Type it mentions. The separate concepts of invariants, constraints, behavioral rules, and authored Rules are discussed by [Process Rule](../../process/rule/rule.md) and [Modeling](../../knowledge/modeling/modeling.md).

### Concepts Outlive Their Labels

A concept is judged by the work it does in the model, not accepted or rejected solely because of the tradition that named it. Rejecting a vocabulary must not discard a useful concept without identifying what replaces its function. Modeling and the relevant Type role decide whether the concept belongs in the system.

### Type and Relations

A Relation connects Types but is not automatically a Type role. A relation may itself deserve a Type when the domain gives it independent identity and responsibility; that decision uses the same modeling criteria as any other Type.

## The Type Module

The shared Type contract is declared in [type.kh](protocol/type.kh). Its Type identity is exposed through [Type_Identifier](protocol/identifier.kh), and the identifier's general construction contract belongs to [Identifier](../../identity/identifier/identifier.md). Human-facing details are declared in [detail.kh](protocol/detail.kh). The Type module's support metadata is separate from runtime value lifecycle; runtime creation, initialization, and reclamation belong to runtime and memory owners.

A Type collection is a separate responsibility. [Types](../types/protocol/types.kh) owns registration and Type-definition lookup: GetByID resolves a supplied Type_Identifier to the exact registered definition and does not mint an identity or an instance. This module owns neither collection membership nor a registry.
