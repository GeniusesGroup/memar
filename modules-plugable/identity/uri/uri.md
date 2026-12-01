---
Title: "Identity URI"
Labels: Draft
---
# URI

## Meaning
A URI is a standardized spelling that can identify or locate a resource. Its syntax is defined independently of the identity of a Memar subject and does not itself guarantee that the spelling resolves or that following it accesses the resource. The generic syntax contract is [`URI`](../../net/uri/protocol/uri.kh).

## URI to Identifier
A URI spelling may be associated with the identity of a subject in Memar. This module owns that optional association, and its target is the subject's `Identifier`. The URI spelling does not mint another identity or wrap the target in a second identifier. A subject can retain its Identifier without having any URI spelling.

`IdentifierURIStorage` saves an association, retrieves one by URI, and lists URI values by Identifier. The association record carries the URI, target Identifier, originating Request, and audit Time. A URI spelling is an unambiguous lookup key; one Identifier may have several URI spellings. Association history is audited, and a spelling is not edited in place.

## URI edges
Optional spelling and identification protocols live under this module's [`edges/`](./edges/). Each edge owns its own URI form, syntax, and validation and binds a spelling to the Identifier of its subject. URI-specific validation and presentation are optional capabilities; subject modules depend on their own Identifier contracts and acquire no URI work merely because they can have alternate spellings. A preview link is one such optional presentation ([preview-link widget](./widgets/preview-link/preview-link.md)).
