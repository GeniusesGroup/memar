# Text tokenization
Text tokenization retains the ordered Token occurrences produced by a selected
token-producing service. The service defines its segmentation policy. A Token
need not be a Sign recognized under a Language's conventions.

## Articles
- https://en.wikipedia.org/wiki/Lexical_analysis

## Model
- `(Text)-[:tokens_by {source_version, tokens}]->(Service)`
- The relation is owned by Text. Its Khayyam contract is [Text_Tokens_By_Relation](protocol/text-tokens-by.kh).
- The edge stores the result for one Text version and one concrete token-producing service identity.
- A change affecting tokens requires a new service identity. A Text edit makes results for the previous Text_Version stale.

## Ownership
A Text token occurrence is the result of Text's modality-specific lexical segmentation. It is not automatically a Language sign occurrence; the separate Language relation is added only when interpretation under a Language's conventions establishes that mapping (the Language domain's sign-occurrence relation).

[Text Token](protocol/token.kh) owns the identity of a Text segmentation occurrence and its source positions. It may be mapped to a Sign occurrence when the language conventions establish that mapping.

Text owns the retained tokenization result and its freshness rule. A selected token-producing service supplies segmentation and offsets. Text resolves each exact spelling to a Text identity before retaining ordered [Text_Token](protocol/token.kh) occurrences. The [Resolve_Lexical_Token](../../services/resolve_lexical_token/protocol/resolve-lexical-token.kh) service returns an existing Text_Identifier without creating a second identity for the spelling. Text creation remains a separate operation. A Text Widget can coordinate reading, segmentation, lookup and retention.

Each Text_Token occurrence carries the exact-spelling Text identity; repeated occurrences may point to the same Text identity while retaining their own positions. Token ordinals and character start offsets are separate coordinates. The legacy Go model mentions Weight and score fields, but the active Khayyam Text_Token contract does not carry them; their producer, scale and meaning remain unresolved and must be modeled by the owner before they are reintroduced. They do not define an active semantic association metric. The legacy Go model also commented out BackLinksNumbers, which is not an active field. Provider-native numeric token codes remain mappings inside the adapter for the selected lexical service; the stored relation retains Text identity.

## Policies
- A result can be reused only for the same Text identity, Text_Version, and concrete token-producing service identity.
- A Text edit invalidates only results derived from an earlier Text_Version.
- The service identity binds the profiles, their order, projection and preprocessing that affect the result. A generic Lexer invoked with different profiles does not by itself identify one reusable result.
- The stored token sequence is ordered Token occurrences that reference exact-spelling Text identities and retain source positions. Provider-specific integer codes are mappings inside the adapter for the selected Lexical.

## Articles
- https://en.wikipedia.org/wiki/Lexical_analysis

## Source
> Source: `modules/mind/language/text/edges/tokens/protocol/text-tokens-by.kh` (in code).
