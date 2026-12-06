---
Title: "Scope Types in Method Signatures"
Labels: Draft
Start Date: 2026-10-02
ID: 497484
---
# Scope Types in Method Signatures

## Abstract

This analysis relates the Type Scope contract to Method signature positions, Scope declaration placement, and runtime representation. It records the supported model and keeps target-specific behavior separate from language meaning.

## Type identity and signature positions

A Scope has its own Type identity and defines a semantic boundary ([Type Scope](../../../../modules/math/type-scope/type-scope.md)). A Method signature position names a Type. A declared Scope Type can occupy a position when the owning contract permits that Type role; the Scope is named by its Type name, not by writing the sc selector in the signature. The selector declares the Scope role; it is not itself the name of a particular Scope Type.

The Khayyam source contract gives Scope Types the same Type-level declaration status as other Type roles. It admits source-unit Scope declarations and nested Scope declarations in executable Method or Scope bodies. Capsule and Abstraction bodies keep their distinct member and composition forms. Type Include makes an included declaration available by name while preserving the identity it supplies ([Type Include](../../../../modules/math/type-include/type-include.md)).

An organization may impose a narrower placement policy. Such a policy is separate from the language grammar and does not change whether a declared Scope is a Type.

## Scope body environment

A source-unit Scope has the source unit's visible Type and import environment. It has no enclosing Method receiver or local Variables to capture. A nested Scope is declared in an executable body and has that declaration-site context.

These environment statements are part of the current Khayyam language model. A target must preserve the distinction rather than accidentally give a source-unit Scope access to Method state. Passing runtime values to a source-unit Scope must use a contract that explicitly admits those values.

## Method and control-flow relations

A Method signature can name a Scope Type in an ordinary Type position. The Type Method domain still owns the shared callable contract, including the open questions of complete signature compatibility and which Type roles may own Methods ([Type Method](../../../../modules/math/type-method/type-method.md)). The source form alone does not decide how a Scope is invoked, whether a target uses a function or another representation, or how execution is scheduled.

The Process Control Flow contract may define an operation that receives a branch Scope and determines when to run it. It does not require one named Capsule per branch or one universal runtime representation ([Control Flow](../../../../modules/process/control-flow/control-flow.md)).

## JavaScript target evidence

The current JavaScript target represents a source-unit Scope as an exported function with no enclosing Method parameters. A Method can receive that Scope Type by name, and the emitted call passes the same function value. The target represents nested Scopes as functions within their declaring executable body, where they can use that body's context. These are JavaScript realization choices, not additional Khayyam syntax or universal Type requirements. See [the Scope target test](./tests/scope.test.ts), [the target emitter](./src/emit.ts), and [the program reader](./src/program.ts).

## Questions outside this contract

The shared contracts do not yet define a target-independent call/entry mechanism for a Scope, whether a Scope Type may own Methods, or the scheduling and lifetime of Scope execution. Those questions belong to the Type Method, Runtime, Memory/Reference, and Control Flow contracts that own them. They do not make a named Scope Type invalid in a Method signature.
