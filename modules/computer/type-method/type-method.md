# Type Method

## Abstract

A Method is a Type role for callable behavior. Its identity belongs to the declared behavior contract; it is distinct from any individual invocation, runtime activation, or reference used to reach it.

## Responsibility

A Method contract relates three things: the Method Type, its owner Type, and the callable signature. The owner relation gives the behavior a place in the Type model; the signature names the requirements for invoking it. Neither relation makes a Method an instance of its owner.

A Method declaration and its execution are separate. A declaration can establish a callable contract even where no executable body is supplied. An Abstraction may require a Method without owning its implementation. A concrete Type supplies behavior through its own declaration or an inherited declaration when the applicable conformance contract permits it.

A Method Type's identity is not an invocation identity. Repeated invocations of one Method remain uses of the same declared Method; each call's activation, local variables, scheduling, and runtime references belong to the execution and memory contracts. This distinction allows one declaration to be called many times without turning each call into a new Method Type.

Methods may compose or delegate to other Methods. Composition makes a behavior relation explicit; it does not merge the identities of the Methods or transfer their ownership. The Method that delegates still owns its outward contract, and the delegated Method remains owned by its declared Type.

The owner relation, inheritance, Abstraction conformance, and execution are different relations. A Method being declared for a Type does not by itself make that Type interchangeable with another Type. Conformance and substitution are judged by the relevant Type contract.

## Khayyam realization

Khayyam declares a Method with `tp Name mt ...`. Its owner group, influencing and influenced groups, body forms, and call syntax are specified in [Method in Khayyam](../khayyam/method/method.md). That document describes the language realization; this document describes the Type role.
