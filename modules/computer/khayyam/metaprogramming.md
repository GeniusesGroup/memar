# Metaprogramming in Khayyam

## Abstract

Metaprogramming concerns programs or tools that inspect, generate, or transform program structure. This document places that concern beside Khayyam's source-language guide; it does not add a source form or claim behavior that the shared Type and Compiler contracts do not state.

## Distinct capabilities

Behavioral wrapping, source transformation, and structural inspection are different capabilities. A decorator-like mechanism changes or surrounds behavior; a macro-like mechanism transforms source or declarations; reflection exposes information about declared or running structure. The convenience of one does not make it a substitute for another.

The common design question is what a reader can discover from the declarations and what authority a tool receives. A transformation can remain reviewable when its output is ordinary source that can be inspected. Structural inspection can be bounded by an explicit contract describing what information is exposed. Neither choice, by itself, implies a universal capability on every Type.

## Khayyam boundary

Khayyam's source-role overview is in the [language guide](khayyam.md). The shared Type and Compiler protocols do not define a general decorator, macro-expansion, or reflection contract. The absence of such a contract means this document makes no promise that a Type can be inspected or transformed through a shared interface.

[Type Implementation Intent](../type-implements/implements.md) gives tooling a declared intent to inspect for scaffolding. It is not a general reflection protocol and does not grant access to runtime state. A future structural-inspection capability would need its own contract, its own exposed information, and an explicit relation to the Types that provide it.

## Design questions

The shared contracts do not yet settle whether a language-level feature should wrap Method behavior, transform source, or expose declared structure to tools. A design decision must state how the behavior or transformation remains inspectable and what information an inspection capability is authorized to reveal. These are open design questions, not capabilities implied by the existing Type roles.

## Capsule structure

Capsule access and the methods through which a Capsule exposes behavior belong to [Type Capsule](../type-capsule/type-capsule.md). A tool's interest in the Capsule's structure does not itself grant access to that structure; any such access must follow the contract that owns it.
