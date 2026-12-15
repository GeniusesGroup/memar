---
Title: "Service Contract"
Start Date: 2026-10-05
ID: 497544
---
# Service Contract

## The rule
A module offers work to external callers through a service in its own service folder. The service must be understandable from its own contract without a tour of the module's implementation. A module needs no service when it has no external caller.

A service uses the shared handler contract for invocation. A domain-specific action method on the service abstraction duplicates that contract. A service owns its contract for the work it offers. Declare its request and response separately in its own protocol folder, composing the appropriate process abstractions. Express invocation failure through the handler's error channel. The response describes the service's successful output. The service composes its own typed request and response observers. Declare their intent to implement the general observers through [Declared Abstractions](../../../../math/type-implements/protocol/implements.kh). An intent declaration alone does not establish structural conformance.

A service composes its domain identifier observer. A caller identifying a service uses the service's own observer even when the underlying identity is shared with another role. Follow [A Domain Identifier Composes Identifier](../../../../identity/identifier/rules/domain-identifier-composes-identifier/domain-identifier-composes-identifier.md).

A request or response composes the owner’s observer for a subject or identifier it carries. Introduce a distinct observation only when the existing observer cannot express it. Follow [Observer and Mutator](../../../../math/type/rules/observer-mutator/observer-mutator.md).

A base service performs one domain act. It changes only facts its owner owns and does not assemble other services' answers or maintain a private response cache. When a caller needs several acts, compose the owners' services in a widget. Response caching, where permitted, belongs to the [service SDK](../sdk-caches-answers/sdk-caches-answers.md). Follow [Widget Aggregates](../../../../computer/ui/rules/widget-aggregates/widget-aggregates.md).

Name a service for its act and subject in the owning domain. A relation service preserves the direction and scope of the relation it operates on. A relation list returns records of that relation without hydrating neighboring entities. A generic structural graph query may expose edge records across relation types when its graph-owned contract makes the query scope and continuation guarantees explicit. Domain query services follow [Service Query Faces](../ids-or-detail-never-both/ids-or-detail-never-both.md) for cardinality, access paths and pagination.

A service's contract must make its purpose, inputs, possible refusals, outputs and limits clear to its caller. State these in the service declaration and its associated abstractions and errors. Keep shared storage mechanisms with their owner and import them where needed. A second repository interface that repeats the service's acts creates a parallel boundary.

## Scope
This rule governs the shape of services offered across module boundaries. Registration and retrieval follow the [Process Service module](../../service.md). The consuming runtime owns invocation and admission policy. Shared libraries and mechanisms remain in the modules that own their subjects.
