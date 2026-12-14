---
Title: "Process Service Python Generator"
Labels: Draft
---
# Python Generator

## Boundary

This pluggable module owns Python source transformations for Process Service realizations. Its update service takes Python source text, the target class name, and complete method declarations resolved by its caller from the Service's Khayyam abstraction closure, including each method's default body. It returns updated source text and leaves persistence to the caller.

The caller passes complete undecorated synchronous instance-method declarations resolved from the Service's Khayyam closure. Each begins with def, takes self first, and includes its default body (usually an empty result). The generator adds missing methods, preserves plain methods whose signatures match, and refuses a same-named method with a different form or signature. The same method updater scaffolds Python Error detail methods when the caller supplies those declarations from an Error Type. It preserves unrelated source and does not resolve Khayyam includes, define a Type contract, write files, or execute generated code.

## Changelog

- 2026-12-13: A fresh independent Khayyam review approved the pure Python source updater: it adds missing Service methods from caller-supplied declarations with defaults, preserves compatible implementations, and refuses signature or method-form drift (task `20261210-T195516.587274200Z-CD8256BF39BCE4BA`).
