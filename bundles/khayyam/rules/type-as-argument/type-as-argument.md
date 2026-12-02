---
Title: "Type as Argument"
Labels: Draft
Start Date: 2026-09-29
ID: "497406"
---
# Type as Argument
This is the rule for passing a bare type or a method value where a capsule or abstraction instance is expected. It is a governance rule of this repository: [Type Method → Type-level arguments for `sc` and `mt`](../../../../modules/computer/compiler/compiler.md#an-argument-position-may-hold-a-variable-or-a-type) states what the compiler accepts; this rule states what this repository discourages.

## The rule
- **Bare type where a value is expected**: passing a bare type name where the signature expects a capsule or abstraction instance is a governance smell; the [Linter](../../../../modules/computer/linter/linter.md) may flag it.
- **Method arguments follow the receiving contract.** A Method Type passed at a type-level position does not, by itself, imply closure capture or Capsule construction; those semantics must come from the receiving Type and the selected runtime.

Type-level arguments for `sc` and `mt` positions that the signature explicitly allows remain valid.

## Why it exists
The grammar permits type-level arguments for control-flow libraries; using that mechanism to smuggle implicit state or to pass types where values belong obscures ownership and works against sovereign encapsulation.

## Keep it or drop it
An organization may allow closure-style method values or bare-type calls in generated or FFI glue code. This repository flags them in authored domain code.

## What this rule does not claim
- It does not claim the grammar forbids type-level `sc` or `mt` arguments where the signature requires them.
- It does not claim every bare-type pass is wrong — only that it is a smell worth reporting.
- It does not replace the closures-as-implicit-capsule language decision; it reinforces it at the linter layer.
