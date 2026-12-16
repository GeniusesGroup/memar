# Service
A Service offers callable behavior to callers outside its owning module. Its Service_Identifier names its Type identity. The Request identifies any subject of a particular invocation; the Service identity does not identify that subject. Its contract makes the work and its limits visible to those callers. The [Service Contract](rules/service-contract/service-contract.md) governs the shape of that offer.

The [Service abstraction](protocol/service.kh) and [Handlers abstraction](protocol/handlers.kh) define the callable surface. A Service declares its Importance for scheduling each invocation, regardless of execution location. The consuming runtime owns admission and execution policy. The handler contract distinguishes ordinary calls from the restricted incoming-call entry point.
