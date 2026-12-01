---
Title: "Identity URI"
Labels: Draft
---
# URI

## Meaning
A URI is a textual value constrained by URI syntax. The `URI` contract composes the shared [`Text`](../../../modules/knowledge/text/protocol/dt-text.kh) abstraction; the syntax contract is [`URI`](../../net/uri/protocol/uri.kh). A URI spelling may identify or locate a resource, but the spelling alone does not guarantee that it resolves or that following it accesses the resource.

## DataModel
`DataModel` is the stored association of a URI spelling with an existing `Identifier`. It records the URI, target Identifier, originating Request identifier, and the request's asked-at Time. A URI spelling resolves to at most one Identifier; an Identifier may have several URI spellings. Adding a spelling does not mint an identity, and a recorded spelling is not edited in place. The collection of those records is [`DataModels`](./protocol/data-models.kh).

The association is exposed through [`Add_URI_Identifier`](./services/add-uri-identifier/protocol/add-uri-identifier.kh), [`Get_URI_Identifier`](./services/get-uri-identifier/protocol/get-uri-identifier.kh), and [`List_URI_Identifier`](./services/list-uri-identifier/protocol/list-uri-identifier.kh). Get addresses one record by URI; List pages through the records of one Identifier.

## URI edges
Optional spelling forms, schemes, syntax checks, and presentations live under this module's [`edges/`](./edges/). Each edge owns its particular URI form and validation; subject modules depend on their own Identifier contracts and acquire no URI work merely because they can have alternate spellings. A preview link is an optional presentation ([preview-link widget](./widgets/preview-link/preview-link.md)).
