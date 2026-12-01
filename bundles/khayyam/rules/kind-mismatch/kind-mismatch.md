---
Title: "Kind Mismatch"
Labels: Draft
Start Date: 2026-09-26
ID: "497334"
---
# Kind Mismatch
This rule is withdrawn by the unified Type import model. Khayyam has one Type declaration form, `tp`, and one Type import form, `tp … in`; `vr` is a Type subtype and is imported through `tp … in` like every other Type.

## The rule
The former distinction between a Type import and a Variable import no longer exists. Imports resolve Type identities; the imported Type's role is determined by its own declaration.

## Why it exists
This rule records the withdrawn Type-versus-Variable import distinction. Runtime reference semantics are described by runtime companions.

## Keep it or drop it
The content remains for record/history; it no longer governs Khayyam.

## What this rule does not claim
- There is no Type-versus-Variable inclusion mismatch in the unified model: every `in` includes a Type identity, and the Type role is determined by its declaration.
- A Variable Type is included through the same Type import form. Runtime reference initialization is outside `in` and is described by runtime and Memory/Reference contracts.
- It does not claim a diagnostic message, a code, or a recovery behavior; the diagnostics contract is deferred and the label is an implementation label.
