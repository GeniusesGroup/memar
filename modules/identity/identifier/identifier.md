---
Title: "Identifier"
Labels: Draft
---
# Identifier
## Abstract
Identifier owns the shared identity value and generation protocol used throughout Memar. A domain gives an identity its meaning and lifecycle; the common owner supplies its creation and comparison. This keeps independently delivered modules interoperable without an organization-specific allocation agreement.

## Introduction
### Motivation
A private allocator or truncated identity in each consumer makes the same declared concept depend on where it is used. A shared identity is retained by its subject and derived into every realization that uses that subject.

## Explanation
### Shared ownership
The shared [Identifier](protocol/identifier.kh) protocol keeps identity and its initialization under one owner, with its companion details. Type declarations, streams, calls, frames and retained instances reach the same generation owner. The domain consuming an identifier owns what it identifies, when it comes into existence and how long it remains in use.
### Definition and realization
A declared Type retains its identity in its authoritative definition. SDKs and implementations of that published contract derive it from that definition. Selecting a destination selects the organization serving the contract.
### Presentation
[Identifier](protocol/identifier.kh) composes the shared Codec and Stringer contracts directly. Conversion bindings select supported formats and calendars while consumers retain one identity abstraction. Native reference bindings live in [value.py](value.py) and [readable.py](readable.py). Consumers reuse the owner conversion for known Identifier values and handle its refusal when the required conversion is unsupported. An agreed persistence profile keeps durable spelling stable while localized display follows the receiving context.
### Admission
The delivered SDK brings the shared declarations into the consuming bundle. [Register_Type / Get_Type](../../math/type/services/register-type/protocol/register-type.kh) supplies the catalog boundary used when the bundle checks its SDK dependency closure. Conflict checking protects the assembled executable and complements the generation contract.
### Domain use
A domain names its retained subject with <Subject>_Identifier composing this module ([A Domain Identifier Composes Identifier](rules/domain-identifier-composes-identifier/domain-identifier-composes-identifier.md)). URI nodes have their own URI_Identifier; a subject domain that refers to a URI owns the relation from its subject to that URI node ([Alternate Spellings Live Under URI](rules/alternate-spellings-under-uri/alternate-spellings-under-uri.md)). The URI node never replaces the identity of the subject it identifies.
