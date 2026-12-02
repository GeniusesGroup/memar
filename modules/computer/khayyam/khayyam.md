---
Title: "Khayyam - Programming Language"
Start Date: 2025-04-24
ID: 484848
---
# Khayyam - Programming Language
Khayyam is a source language for declaring named Types, their relations, and callable behavior. This guide presents its source forms. The domain meaning of each Type role belongs to the corresponding Type module.

## Abstract
Khayyam provides a compact syntax for Type declarations, Type inclusion, Methods, and scoped constructs. It does not define the concepts of Type theory or framework policies; its forms express concepts whose contracts are owned by their domain modules.

## Introduction

### Motivation

Khayyam makes domain declarations and their relationships visible in source. Its syntax is a means to express a model, not the owner of every concept that model uses.

### Methodology

Read this document for Khayyam source forms. Read the linked domain module for the meaning of the declared concept, and the relevant realization documentation for implementation-specific behavior.

## Explanation

### File Extension

Khayyam source units use `.kh`. How a project locates and resolves a source unit is a tooling concern described in [Khayyam Project Resolution](./modularity/modularity.md).

### Keywords

`tp` begins the declaration forms shown below. The following token selects a source form.

#### Language Keyword in a Glance

| Declaration form |
| --- |
| `tp Name in "URI"` |
| `tp Name vr { Parent }` |
| `tp Name cp { … }` |
| `tp Name mt …` |
| `tp Name ab { … }` |
| `tp Name sc { … }` |

A quoted form appears as a Type Include URI or a Method call argument; it is not a general value literal. The receiving Method and the Type Include contract define those positions.

### Declaration lines and names

This guide does not set organization-specific naming conventions or duplicate a compiler's lexical specification. Use the language and tool documentation for the exact grammar accepted by a particular realization.

### Type

The shared Type model defines Type identity, contract, inheritance, and conformance. Khayyam provides source forms that express Types and relations; it does not redefine that model. See [Type](../type/type.md#definition-of-type).

#### Type Inclusion (`in`)

The `in` form expresses a Type Include relation. Its domain meaning belongs to [Type Include](../type-include/type-include.md); source-resolution behavior belongs to [Khayyam Project Resolution](./modularity/modularity.md). Actual inclusion declarations appear in [time.kh](../../time/protocol/time.kh).

#### Variable Type (`vr`)

The `vr` form declares a Variable Type and its parent relation. The Type Variable module owns the role's meaning; actual declarations appear in [event.kh](../../process/event/event.kh).

#### Capsule

The `cp` form declares a Capsule Type. The shared role belongs to [Type Capsule](../type-capsule/type-capsule.md); Khayyam's Capsule source form and member treatment are described in [Encapsulation in Khayyam](./encapsulation/encapsulation.md). [second.kh](../../time/duration/second.kh) is an actual Capsule declaration.

#### Method

Khayyam declares callable behavior with the `mt` Type role. A declaration identifies its owning Type and two ordered groups of positions; a call supplies those groups in the same order. The shared role belongs to [Type Method](../type-method/type-method.md); its contracts are declared in [method.kh](../type-method/protocol/method.kh) and [methods.kh](../type-method/protocol/methods.kh). Actual declarations and calls appear in [time.kh](../../time/protocol/time.kh) and [epoch.kh](../../time/protocol/epoch.kh).

##### Method Structure

The owner is the receiver Type named by `self`; the two groups are the positions used by the call. Type Method owns the shared relation between a Method Type, its owner, and its signature.

###### Key Rules

The declaration and call preserve the order of the owner and both groups. The Type Variable and Memory Reference contracts own variable and referent identity; Khayyam's group spelling does not define storage or aliasing policy.

##### Method Invocation Rules

A call names its receiver and Method, then supplies the two declared groups. The call is a source form; resolution and execution belong to Compiler and the selected target.

##### Type-level arguments for `sc` and `mt`

Scope and Method Types may be supplied only at positions whose signature accepts a Type-level argument. [Compiler](../compiler/compiler.md) owns argument classification and lowering.

##### A method implements an abstraction by methods of its own

Method ownership and Abstraction satisfaction are separate Type relations. The applicable contracts are in [Type Method](../type-method/type-method.md) and [Type Abstraction](../type-abstraction/type-abstraction.md).

##### Body-less Methods (FFI and Contracts)

An omitted body and an explicitly empty body are distinct source forms. The language source form does not specify linking, foreign calling conventions, or target artifacts; those belong to Compiler and the selected target.

##### Influencing and Influenced Variables, Not Inputs and Outputs

An influencing position supplies a value or referent whose state may affect the call. An influenced position is one the call may affect or use to communicate a result. These are roles of positions in a particular call, not permanent categories of a Type or Variable. The group names do not define how the target passes or stores them; Variable identity, reference behavior, and mutation guarantees belong to their owning domains and realization.

##### No Dedicated fn/func Keyword

Khayyam has no separate `fn` or `func` declaration role. Callable behavior uses the Method Type role and an explicit owner.

##### Composition Depth as a Decomposition Signal (No Expression Chaining)

Method calls are not chainable expressions. A sequence names its calls and intermediate positions explicitly; this source choice does not impose a responsibility rule on a Method.

#### Abstraction

Khayyam declares an Abstraction Type with the `ab` role. Its shared Type meaning belongs to [Type Abstraction](../type-abstraction/type-abstraction.md), declared by [abstraction.kh](../type-abstraction/protocol/abstraction.kh). Actual declarations and composition appear in [error.kh](../../process/error/protocol/error.kh).

##### What Is an Abstraction in Khayyam?

An Abstraction is a Type role for a behavioral contract. Its Type identity and relation to satisfying Types are described by Type Abstraction.

##### Defining an Abstraction

An Abstraction may compose other Abstraction Types. Required Methods are separate declarations owned by the Abstraction; the shared collection contract is [abstractions.kh](../type-abstraction/protocol/abstractions.kh).

##### Satisfying an Abstraction

Khayyam uses structural satisfaction: the available Methods of a Type are checked against the Abstraction's requirements under the Type compatibility rules. The source language has no separate `implements` declaration.

##### What You Cannot Do

An Abstraction-owned Method has no executable body, and its signature follows Khayyam's Abstraction-only Type restriction. Khayyam has no default Method implementation owned by an Abstraction.

##### An Abstraction Contract and a Concrete Type

Abstraction identity, composition, conformance, and contract-based substitution belong to [Type Abstraction](../type-abstraction/type-abstraction.md#contract-and-satisfaction).

##### Sharing Behavior Across Implementations

An Abstraction does not route calls to a shared implementation. Shared behavior is owned by a Type and must be reached through an explicit Method or delegation.

##### Dispatch Strategy

The source declaration does not select dispatch behavior. Compiler and target contracts own resolution and execution.

##### Abstraction Realization (Implicit Satisfaction)

Structural satisfaction is the language's conformance choice; Type Abstraction and [Polymorphism in Khayyam](./polymorphism/polymorphism.md) own the shared relation and signature compatibility.

##### Deliberate Satisfaction Is Composed, Not Declared

A structural match does not require an `implements` marker. A separate tooling intent contract is owned by [Type Implements](../type-implements/implements.md); it does not replace satisfaction.

##### Rejection of Default Implementations

An Abstraction declares required behavior without an executable default body. Shared executable behavior remains with a behavior-providing Type.

##### Abstraction Validation and DX Scaffolding

Conformance diagnostics and source scaffolding belong to the relevant Compiler or project tooling contracts.

##### Behavior Over Type Identity

A shared behavioral contract does not merge the identities of the Abstraction and the Types that satisfy it; see [Type Abstraction](../type-abstraction/type-abstraction.md#contract-and-satisfaction).

###### A Note on Parametric Polymorphism

Khayyam's supported parameterized forms and limits are described in [Polymorphism in Khayyam](./polymorphism/polymorphism.md).

#### Scope

The `sc` role expresses a Scope Type. Scope is a Type-defined semantic boundary, not a synonym for a Method-body block or a source-placement rule. See [Type Scope](../type-scope/type-scope.md). Khayyam does not define Scope as limited to Method bodies.

### Modularity in Khayyam

Khayyam separates source-level reference to a Type from the identity of a Module and from how a project locates or distributes source. The `in` form expresses the Type relation ([Type Include](../type-include/type-include.md)); it does not declare a package or define dependency resolution. Module identity is defined by [Modularity](../../knowledge/modularity/modularity.md), and project-level source resolution is described in [Khayyam Project Resolution](./modularity/modularity.md).

### Variable and runtime values

A Type declaration expresses a contract; it does not by itself create an instance, runtime reference, or source binding. Initialization, reference identity, storage, and execution belong to runtime and memory domains. The distinction between the Variable Type role and runtime references is defined by [Type Variable](../type-variable/type-variable.md).

### Domain-Driven Arithmetic

Khayyam does not assign built-in arithmetic meaning to domain operations. A domain operation is expressed through the Method contracts of the Types that own it; value contracts and their operations are defined by the relevant domain modules.

### Mechanism Summary

- `tp` begins each listed declaration form.
- `in` expresses a Type Include relation.
- `vr`, `cp`, `mt`, `ab`, and `sc` express Type roles.
- A declaration's role semantics belong to its Type domain module.
- Type declarations do not, by themselves, create runtime instances or references.

### How Khayyam realizes Memory

Khayyam source forms do not choose a universal allocation, storage, or reclamation strategy. Those contracts belong to [Memory](../memory/memory.md) and the applicable runtime and Type realizations.

### Khayyam Is Not Its Own Compiler or Runtime

A source form and its domain meaning are distinct from the implementation that parses, analyzes, lowers, or executes it. Compiler and runtime behavior belongs to [Compiler](../compiler/compiler.md) and [Runtime](../runtime/runtime.md).

### Separation of Syntax and Governance: A Principle

Khayyam syntax expresses declarations and relations. Framework policies operate over those declarations through their own domain contracts; this guide does not add policy-specific keywords.

### The Grammar Refuses Protocol Semantics

A source form expresses a general language concept. A protocol's particular guarantees remain in the protocol and domain that own them.

### Minimal Legislation: A Principle

The language guide states source forms and their shared meaning. Tool-specific conventions and organization-level policies belong to their respective owners.

### Execution Semantics Philosophy

Khayyam source states the model that a program expresses. A compiler and runtime realize that model under their own contracts; their implementation choices do not automatically become language concepts.

### Behavior Over Type Identity

Type identity, explicit inheritance, and Abstraction conformance are distinct parts of the shared Type model. See [Type](../type/type.md#type-identity) and [Type Abstraction](../type-abstraction/type-abstraction.md).

### Type Principles Realized

Khayyam uses Type declarations to express domain identities. The shared Type model and the role-specific Type modules define those identities and roles; this guide records the syntax used to express them.

### System-Modeling Language Philosophy

Khayyam is intended to make named domain concepts and their relationships expressible in source. It leaves each concept's definition with its domain owner.

#### Long-Term Architectural Potential

The language's source forms can evolve as the domain model develops. A form is not a claim that the language owns the runtime or policy concepts expressed through it.

### Self-Documenting Code and Naming

Source declarations give names to the concepts they express. Human-facing Type details and project naming policy are defined by their respective owners.

### Syntactic Atomicity and Semantic Clarity

A source form should communicate one declaration role clearly. Whether a form succeeds in doing so is judged by its domain meaning and use.

### Domain Modeling Principles

Domain modeling determines which concepts deserve independent Type identities. Khayyam provides syntax to express the resulting model; the modeling method belongs to [Modeling](../../knowledge/modeling/modeling.md).

#### Resistance to Primitive Obsession

A domain concept should have an identity suited to its meaning. Its representation and encoding belong to its realization.

#### Resistance to Utility-Oriented Architecture

Methods belong with the Type contracts that own their behavior. Project organization does not alter that ownership.

### Naming

Khayyam is named after Omar Khayyam. The language's concepts and syntax are defined by their domain contracts and this source guide.
