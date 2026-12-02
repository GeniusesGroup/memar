# Type Method

## Abstract

A Method is a Type role for a named callable contract. Its Type identity belongs to the declared behavior; an invocation, runtime activation, and reference to that behavior have their own identities in their owning domains.

## Responsibility

Type Method owns the shared relation between a Method Type, its declaring Type, and its callable contract. The contract is declared in [method.kh](protocol/method.kh), and the ordered collection of Method Types is declared in [methods.kh](protocol/methods.kh).

A Method declaration is distinct from executing it. One declaration may be invoked repeatedly; each invocation's activation, local state, scheduling, and reference behavior belong to execution and memory domains. Declaring a Method for a Type does not by itself establish Abstraction conformance or make that Type substitutable for another.

Khayyam's source form for Method declarations and calls is described in [Khayyam](../khayyam/khayyam.md#method). Compiler and target modules own resolution and realization details.
