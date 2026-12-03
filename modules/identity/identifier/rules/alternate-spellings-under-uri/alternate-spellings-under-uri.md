# Alternate Spellings Live Under URI

## The rule
- **A retained subject's identity is minted and compared only through that subject's <Subject>_Identifier, which composes [Identifier](../../protocol/identifier.kh).** Domains do not mint a second identity for a retained subject from an alternate spelling.
- **The URI domain owns URI nodes and their syntax.** A URI_Identifier identifies the node carrying one syntactically valid URI value through the Text-domain edge. It is not the Identifier of a subject that refers to it or is referred to by it.
- **A subject's relation to a URI node belongs to that subject's domain.** The URI domain parses, registers, and retrieves URI nodes; it does not store a foreign subject Identifier or resolve a URI to that subject. A subject domain that associates a URI with its retained subject does so through its own edge, whose endpoint is the URI_Identifier.
