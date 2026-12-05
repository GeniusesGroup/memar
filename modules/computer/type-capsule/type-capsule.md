---
Title: "Type Capsule"
---
# Type Capsule

## Abstract

A Capsule is an identity-bearing Type role that groups member contracts and Method Types under one Capsule Type. Its shared role contract is declared in [capsule.kh](protocol/capsule.kh).

## Responsibility and membership

A Capsule relates its owning Type to a collection of member contracts and Methods. Membership says which independently identified Types participate in the Capsule's declared structure. It does not create another Type identity, transfer a member's identity, instantiate a runtime value, or select the runtime storage that holds a value.

The Capsule contract composes shared Fields and Methods collection surfaces. [Type Field](../type-field/type-field.md) owns the shared collection contract and the meaning of its elements; [Type Method](../type-method/type-method.md) owns callable behavior and receiver relations. The Capsule's own contract owns what membership means for that Capsule.

A member remains a Type with its own contract. If a Method returns a value of a member Type, that value follows its own Type contract. Containment does not absorb the member Type, transfer its behavior, or give the containing Capsule control over behavior reachable through the returned value.

## Membership and authorization

Membership alone does not decide whether a member can be named, inspected, changed, or replaced. It does not establish a universal public or private rule, and it does not require every interaction with a member to pass through a Method.

Authorization is a policy over identified subjects, Types, operations, and boundaries. A Capsule member's Type identity is therefore relevant to policy: a policy may distinguish a member Type or an owning Type, and the applicable authorization contract defines how that relation is evaluated and enforced. Capsule membership alone neither grants nor denies access. No universal access marker or default privacy rule follows from the Capsule relation.

A Method is one way a Capsule may expose behavior. The existence of a Method does not imply that every member is reachable only through Methods; likewise, a member's presence in the Capsule does not itself make it directly accessible. The applicable Type, operation, and authorization contracts determine those rules.

## Example of nested contracts

As a conceptual example, a configuration Capsule may group separately identified member contracts for a host, port, timeout, and TLS configuration. The grouping does not decide which actor may name or change them. If an operation exposes a Buffer held by a nested configuration Type, the Buffer's own contract and the applicable reference-sharing rules determine what its recipient can do; the outer Capsule does not gain control over that Type merely by containing it. The example illustrates the boundary and is not a declaration from this repository; [event.kh](../../process/event/event.kh) is a real source example of separately declared Variable Types referenced from a Capsule.

### A returned member can expose its own behavior

Suppose a `Tcp` Capsule has a `ReceiveBuffer` Method that provides a `Buffer`, and `Buffer` declares an `Overwrite` Method. A caller that receives a Buffer may use the behavior declared by Buffer, subject to the applicable authorization contract. That use does not bypass Buffer's contract; it is behavior the returned Type makes available. The containing Capsule's membership relation does not let `Tcp` revoke or narrow that behavior after returning the value.

If the `Tcp` API must offer reading without offering Buffer's mutation Methods, its output contract needs to name a Type whose contract provides only the permitted behavior, such as an appropriate read-only Abstraction if one is defined. Returning the full `Buffer` Type states a broader contract. Whether references are shared, copied, or otherwise represented, and which operations a recipient is authorized to perform, remain questions for their owning contracts; Capsule membership alone answers none of them. This is a design boundary for API authors, not a universal privacy or reference-enforcement rule.

## State, binding, reference, and lifecycle

Changing a member's value, changing which value a binding denotes, and changing the runtime state of a referent are different operations. Capsule membership alone does not decide which operation is allowed or how it is represented. Variable, Memory/Reference, authorization, and runtime contracts own those decisions.

Membership also does not establish immutability. A Capsule whose current Methods expose no mutation may still have behavior reachable through a returned value or a shared reference. Immutability depends on the complete reachable contract and applicable reference-sharing rules, not on the member relation alone.

The Capsule relation does not select initialization, storage, allocation, reclamation, or lifecycle. Nor does the absence of a Method body determine the state of a member: a Method contract can be required without providing an implementation. These responsibilities belong to the Type, Compiler, target, Memory/Reference, and runtime domains that own them.

## Boundaries

Capsule structure is the relation among an owning Type, its member contracts, and its Methods. It is not a universal privacy mechanism, a runtime object, a storage layout, or a constructor. Primitive behavior, constants, initialization defaults, access rights, mutability, and lifecycle require their own contracts.

An earlier Khayyam design note proposed representing a constant as a value exposed by a Capsule Method that cannot change after its first initialization, without a dedicated `const` declaration. It distinguished values fixed before execution from values determined during execution. This records that proposal; the current Capsule and Variable contracts do not establish constant initialization timing, immutability, or enforcement.
