# Type Method

## Abstract

A Method is a Type role for callable behavior. Its shared contract is declared by [method.kh](protocol/method.kh); the collection of Method Types is declared by [methods.kh](protocol/methods.kh).

## Identity and ownership

A Method Type has its own Type identity. Its receiver names the Type to which the callable behavior belongs; the receiver Type and Method Type remain distinct. Declaring or calling a Method does not create another Method Type.

One Method definition has one owner. A child Type may gain access to an inherited Method through its declared parent relation, while the Method definition remains at its original owner. Inheritance does not copy the definition or merge the identities of the participating Types. The distinction between a Method's definition owner and the Type through which it is found is important when specifying lookup or override behavior.

## Signature positions

A Method contract relates a receiver to named signature positions. Khayyam source declarations arrange positions in two groups; actual declarations and calls are visible in [time.kh](../../time/protocol/time.kh) and [epoch.kh](../../time/protocol/epoch.kh). The groups preserve the source's position ordering, but their names do not by themselves define value construction, reference passing, aliasing, mutation, or delivery guarantees.

“Influencing” and “influenced” describe the roles assigned to signature positions in the call contract. They do not permanently classify a Variable, and they do not establish who creates an instance or where a result arrives. Those responsibilities belong to the Variable, Memory/Reference, Construction, and runtime contracts that define them.

Some argument positions may admit a Type-level argument such as a Scope or Method Type. The Compiler owns how a source position is classified and analyzed; see [An argument position may hold a variable or a type](../compiler/compiler.md#an-argument-position-may-hold-a-variable-or-a-type).

## Declaration, call, and execution

A Method definition, one source occurrence of a call, and one execution of that call are different things. A call uses an existing Method Type; an execution may create an activation with local state. Activation identity, scheduling, storage, and reclamation belong to Process, Runtime, and Memory.

Khayyam's call forms and the two ordered argument groups are shown in the linked source declarations. A call is resolved and analyzed by the Compiler; a target determines its realization. A Method Type does not prescribe whether a call is inlined, dispatched indirectly, or represented as a runtime object.

## Body presence

A declaration with no body and a declaration with an explicit empty body are distinct source forms. Their distinction is visible to language analysis. Whether an absent body means an external provision, an abstract requirement, or another owner-supplied realization depends on the contract that owns the Method; the Type Method role alone does not define a foreign calling convention or linker protocol.

An Abstraction uses Methods to state required behavior. Which Method bodies a particular source role admits belongs to the Abstraction and Compiler contracts, not to the identity of a Method Type.

## Signature compatibility and lookup

The current Method role protocol does not encode the complete relation between a receiver and its positions, compatibility between a required and candidate signature, or how same-named inherited Methods are resolved. Those are shared contract gaps: a target's current behavior is evidence about that realization, not by itself a guarantee of the Type Method model.
