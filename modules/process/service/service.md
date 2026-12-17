# Service
A Service offers callable behavior to callers outside its owning module. Its Service_Identifier names its Type identity. The Request identifies any subject of a particular invocation; the Service identity does not identify that subject. Its contract makes the work and its limits visible to those callers. The [Service Contract](rules/service-contract/service-contract.md) governs the shape of that offer.

The [Service abstraction](protocol/service.kh) and [Handlers abstraction](protocol/handlers.kh) define the callable surface. A Service declares its Importance for scheduling each invocation, regardless of execution location. The consuming runtime owns admission and execution policy. The handler contract distinguishes ordinary calls from the restricted incoming-call entry point.


A Service is reusable and does not own the scheduling or transport binding of an invocation. Its consuming runtime decides how to execute the call and uses the Service's Importance. A local SDK can bind a callable to work. Designated ingress owns the incoming socket and may bind one invocation through [sRPC](../../net/srpc/srpc.md). HandleIncoming may delegate to Invoke for that same invocation. Independent calls have distinct work identities even when a request object is reused.
