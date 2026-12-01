---
Title: "URI"
Labels: Draft
---
# URI

A [uniform resource identifier](https://en.wikipedia.org/wiki/Uniform_Resource_Identifier) is a locale name in the computer world: it names a resource without saying how the resource is reached.

## Identifier and Model
[`URI_Identifier`](./protocol/identifier.kh) composes [`Identifier`](../identifier/protocol/identifier.kh). [`URIModel`](./protocol/model.kh) composes [`TextModel`](../../knowledge/text/protocol/model.kh), so the subject is Text-domain identity — not a `DataModel` and not a free-standing non-text record.

## Loop edge
The `uri` label on a text is the loop-edge in [`edges-loop/uri`](edges-loop/uri/uri.md): one text with the desired string, read-only once created, created by the user.

## Where a spelling comes from
Syntax and alternate spellings live under [`modules-plugable/identity/uri`](../../../modules-plugable/identity/uri/uri.md). This kernel domain owns the identifier, the Text model, and the uri loop-edge.
