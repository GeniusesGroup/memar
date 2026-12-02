---
Title: "Khayyam - Programming Language"
Start Date: 2025-04-24
ID: 484848
---
# Khayyam - Programming Language

## Abstract

Khayyam is a language for expressing named Type declarations and relations. This document owns Khayyam's source forms and language-level distinctions. A form's domain meaning belongs to the Type role that it expresses; parsing and semantic analysis belong to the Compiler, and target representation and execution belong to the selected realization.

## Source units

Khayyam source units use the `.kh` extension. A source unit contains Type declarations. Project source location and resolution are separate from the Type relation expressed by a declaration; see [Project Resolution](../compiler/project-resolution.md).

A declaration begins with `tp` and has one of the role selectors below. Declaration bodies use braces where that role admits a body. A line break separates declarations; a semicolon is not a declaration separator. The scanner and parser define the accepted lexical details and refusal locations.

## Declaration forms

| Selector | Source pattern | Domain meaning |
| --- | --- | --- |
| `in` | `tp Name in "URI"` | [Type Include](../type-include/type-include.md) |
| `vr` | `tp Name vr { Parent }` | [Type Variable](../type-variable/type-variable.md) |
| `cp` | `tp Name cp { members }` | [Type Capsule](../type-capsule/type-capsule.md) |
| `mt` | `tp Name mt (owner) (influencing) (influenced)` | [Type Method](../type-method/type-method.md) |
| `ab` | `tp Name[TypeParameters] ab { composition }` | [Type Abstraction](../type-abstraction/type-abstraction.md) |
| `sc` | `tp Name sc { scope body }` | [Type Scope](../type-scope/type-scope.md) |

Every form starts with the Type declaration marker. The `in` selector makes an existing Type available through a source URI; it does not declare a new Type identity. The other selectors declare Type roles.

## Type references and inclusion

A Type reference names a Type made visible to the source unit. The `in` form associates a declared name with a source URI that supplies an existing Type; it does not declare a package, module, or alias. Resolving that URI in a project is a compiler/tooling concern. Type Include owns the meaning of the source-level relation; [Project Resolution](../compiler/project-resolution.md) owns how a project finds the source.

A local Type reference and the URI used to find an included declaration answer different questions. Importing a declaration does not create a second Type identity.

## Variable Type declarations

The `vr` form names a new Variable Type and its single parent Type, written inside braces on the declaration line. The parent relation is part of that declaration; it does not rename the parent or transfer its Type identity. The Type Variable domain defines the relation's meaning. Actual declarations are visible in [event.kh](../../process/event/event.kh).

## Capsule declarations

The `cp` form declares a Capsule Type. Its braced body contains references to separately declared Variable Types, one member reference per entry, with entries separated by line breaks. A Capsule body does not declare a member by pairing a fresh local name with a parent Type, and it does not declare an Abstraction. Actual declarations are visible in [second.kh](../../time/duration/second.kh) and [error.kh](../../process/error/protocol/error.kh).

The Type Capsule domain owns the meaning of Capsule membership and its relation to Fields and Methods. The source form alone does not establish an access policy, lifecycle policy, or runtime storage strategy.

## Method declarations and calls

The `mt` form declares a Method Type with three parenthesized groups, in order: owner, influencing, and influenced. A group contains named Type positions. Each position has a local name and a Type reference. The receiver identifies the Type to which the Method belongs. The groups are ordered parts of a signature; their names do not define allocation, reference passing, aliasing, mutation, or storage.

A call names its receiver and Method, then supplies the two groups in the declared order. The call form is a language construct; lookup, signature checking, dispatch, and lowering are Compiler responsibilities. Actual declarations and calls are visible in [time.kh](../../time/protocol/time.kh) and [epoch.kh](../../time/protocol/epoch.kh).

A Method may have no body or an explicit body. These are distinct source forms. The language form does not by itself choose a foreign calling convention, a linker mechanism, or a target representation. The Type Method domain defines the shared callable contract; Compiler and target contracts define analysis and realization.

Khayyam has one callable declaration role, Method. It does not introduce a separate function-declaration selector. Method ownership and the distinction between a Method definition, a call occurrence, and an execution belong to the corresponding Type and runtime domains.

## Abstraction declarations

The `ab` form declares an Abstraction Type. A bracketed parameter list may follow its name; the form may then compose other Abstraction Types in a braced body, with one Type reference per entry. Required Methods are declared as Method Types associated with the Abstraction; an Abstraction body is not an executable Method body.

A Method contract owned by an Abstraction uses Abstraction Types for its signature positions. The language's Abstraction relation is structural: satisfaction is determined by whether a Type supplies the required Method contracts under the applicable signature-compatibility rules. A separate source-level `implements` marker is not part of this declaration form. Type Abstraction owns the meaning of composition and satisfaction; the Compiler owns checks and diagnostics.

A Type parameter relates its occurrences to one selected Type for a use of the contract. That relation is distinct from accepting any Type that satisfies an Abstraction. The syntax and semantic limits of parameterized contracts are described in [Type Abstraction](../type-abstraction/type-abstraction.md).

## Scope declarations

The `sc` form declares a Scope Type. Scope is a semantic boundary, not simply a synonym for whichever block contains its source. Its meaning is defined by [Type Scope](../type-scope/type-scope.md). Placement and analysis of a Scope in a source unit belong to the language and Compiler contracts; the semantic concept is not defined by one example location.

## Language and realization boundaries

Khayyam source forms express Type declarations and relations. They do not specify a universal runtime, allocation strategy, memory representation, scheduler, or target ABI. Those responsibilities belong to Compiler, Runtime, Memory, and the selected target.

Framework policies such as authorization, optional presence, defaults, naming conventions, and implementation intent are not additional Khayyam declaration selectors. Their owning domains define the policy and how it is checked. The language can provide a declaration structure for such concepts without owning their policy.

The [Compiler](../compiler/compiler.md) consumes Khayyam source and analyzes declarations. A target realizes accepted declarations under its own contract. A particular parser or target is evidence about that implementation; it does not, on its own, settle a shared domain model.
