---
Title: "Identity URI"
Labels: Draft
---
# URI

## Meaning
A URI spelling is a textual value constrained by URI syntax. The syntax contract is [`URI`](../../net/uri/protocol/uri.kh), which composes [`Text`](../../../modules/knowledge/text/protocol/dt-text.kh). Kernel identity for a URI subject — [`URI_Identifier`](../../../modules/identity/uri/protocol/identifier.kh) and [`URIModel`](../../../modules/identity/uri/protocol/model.kh) — lives under [`modules/identity/uri`](../../../modules/identity/uri/uri.md).

## URI edges
Optional spelling forms, schemes, syntax checks, and presentations live under this module's [`edges/`](./edges/). Each edge owns its particular URI form and validation; subject modules depend on their own Identifier contracts and acquire no URI work merely because they can have alternate spellings. A preview link is an optional presentation ([preview-link widget](./widgets/preview-link/preview-link.md)).
