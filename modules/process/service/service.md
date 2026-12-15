# Service
A Service offers an operation to callers outside its owning module. Its contract makes the work and its limits visible to those callers. The [Service Contract](rules/service-contract/service-contract.md) governs the shape of that offer.

The [Service abstraction](protocol/service.kh) and [Handlers abstraction](protocol/handlers.kh) define the callable surface. The consuming runtime owns admission and execution policy. The handler contract distinguishes ordinary calls from the restricted incoming-call entry point.
