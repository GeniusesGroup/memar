---
Title: "URI to Identifier"
Labels: Draft
---
# URI to Identifier

## Meaning
A URI is a spelling that can be associated with the identity of a subject in Memar. The target of the association is the subject's `Identifier`; the URI spelling does not mint another identity, wrap the target in a second identifier, or depend on a Thing model. URI syntax is owned by [`net/uri`](../../net/uri/).

## Association
This module owns the optional association between a URI value and an `Identifier`. A spelling may be looked up to recover its associated Identifier, and the URI values associated with an Identifier may be listed. The association record also carries the request and audit time that produced it. Whether a URI kind is valid is decided by its URI protocol; this module does not validate every URI scheme or decide what the target means.

The `IdentifierURIStorage` contract saves an association, retrieves one by URI, and lists URI values by Identifier. A URI spelling is an unambiguous lookup key; one Identifier may have several URI spellings. Saved association history is audited, and a spelling is not edited in place. Storage belongs here because binding alternate spellings to identities is a URI capability, not a foundational identity operation. Implementations can be omitted when a system has no need to resolve those spellings.
