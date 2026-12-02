---
Title: "Type Method"
---
# Type Method

## Abstract

A Method is a Type role for callable behavior with an identity and a contract. Its signature and receiver relation identify what behavior is offered and the Type that owns it.

## Responsibility

A Method's contract is distinct from its execution. A declaration can identify the callable Type and its signature whether or not a realization supplies an executable body. A body-less Method can therefore state a required callable contract without supplying its implementation. Execution, scheduling, activation storage, and runtime resources are owned by their respective runtime and memory domains.

A Method's Type identity is not the identity of an invocation. Repeated calls to one Method remain uses of that Method Type; each invocation's activation and references belong to runtime execution.

Methods are named, referenceable units of behavior. A Method may compose or delegate to other Methods, so behavior can be expressed as an explicit composition rather than hidden inside an unrelated utility owner. Its contract includes its owning receiver Type and its signature. The owner remains identifiable when the Method is composed or invoked.

Methods may form part of an Abstraction's requirements or be supplied by a Type under the relevant conformance relation. A Type can meet a required Method through its own declaration or an inherited declaration when the applicable signature contract allows it. Inheritance, conformance, and behavior ownership remain distinct relations; a Method role alone does not imply that every Type can substitute for another.

The stages of a Method's definition, composition, specialization, and execution describe how its callable contract is established and used. They are not the lifecycle of a runtime instance and do not prescribe construction or reclamation.

## Khayyam realization

Khayyam declares a Method with `tp Name mt ...`. Its signature groups, body forms, and call syntax are described in [Method in Khayyam](../khayyam/method/method.md). This module owns the Type role; the Khayyam module owns its source realization.
