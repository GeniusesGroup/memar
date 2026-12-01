---
Title: "Identity URI"
Labels: Draft
---
# URI

## Meaning
A URI is a textual value constrained by URI syntax. The syntax contract is [`URI`](../../net/uri/protocol/uri.kh), which composes [`Text`](../../../modules/knowledge/text/protocol/dt-text.kh). This pluggable module owns the URI subject end-to-end: identity, Text model, the uri loop-edge, and optional spelling edges.

## Identifier and Model
[`URI_Identifier`](./protocol/identifier.kh) composes [`Identifier`](../../../modules/identity/identifier/protocol/identifier.kh). [`URI_Model`](./protocol/model.kh) composes [`TextModel`](../../../modules/knowledge/text/protocol/model.kh), so the subject is Text-domain identity. Compound role spellings follow [Identifier Naming](../../../bundles/khayyam/rules/identifier-naming/identifier-naming.md) (`URI_Identifier`, `URI_Model`).

## Loop edge
The `uri` label on a text is the loop-edge in [`edges-loop/uri`](edges-loop/uri/uri.md): one text with the desired string, read-only once created, created by the user.

## URI edges
Optional spelling forms, schemes, syntax checks, and presentations live under [`edges/`](./edges/). Each edge owns its particular URI form and validation; subject modules depend on their own Identifier contracts and acquire no URI work merely because they can have alternate spellings. A preview link is an optional presentation ([preview-link widget](./widgets/preview-link/preview-link.md)).
