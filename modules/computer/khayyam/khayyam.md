---
Title: "Khayyam - Programming Language"
Start Date: 2025-04-24
ID: 484848
---
# Khayyam - Programming Language

## Abstract

Khayyam is a source language for declaring Types and their relations. This guide indexes its source forms; the domain contract for each form belongs to the owning module.

## Source units

Khayyam source units use the `.kh` extension. Project-level source location and resolution are described by [Project Resolution](../compiler/project-resolution.md).

## Declaration forms

The `tp` declaration form is followed by a form selector. `in` refers to a Type declared elsewhere; the other selectors name Type roles.

| Form | Meaning owner |
| --- | --- |
| `in` | [Type Include](../type-include/type-include.md) |
| `vr` | [Type Variable](../type-variable/type-variable.md) |
| `cp` | [Type Capsule](../type-capsule/type-capsule.md) |
| `mt` | [Type Method](../type-method/type-method.md) |
| `ab` | [Type Abstraction](../type-abstraction/type-abstraction.md) |
| `sc` | [Type Scope](../type-scope/type-scope.md) |

Type Include is a relation to an existing Type, not another Type role. A source reference to a Type is also distinct from resolving the source unit that declares it.

## Type relations

Shared Type identity and relations between Type definitions belong to [Type](../type/type.md). Each role-specific module owns its role contract. Type Include owns source-level reference to an existing Type; Compiler owns parsing and semantic analysis; a target and runtime own realization and execution.

## Compiler boundary

This guide is an index to the domain contracts and source forms. It does not specify organization policy or target behavior. The [Compiler](../compiler/compiler.md) owns language analysis; target-specific lowering and execution belong to their respective modules.

## Related language concern

[Metaprogramming in Khayyam](metaprogramming.md) discusses source transformation and structural inspection without adding source syntax to this guide.
