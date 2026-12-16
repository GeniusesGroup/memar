# Text tokenization
Lexical tokenization is conversion of a text into (semantically or syntactically) meaningful lexical tokens belonging to categories defined by a "lexer" program. In case of a natural language, those categories include nouns, verbs, adjectives, punctuations etc.

## Articles
- https://en.wikipedia.org/wiki/Lexical_analysis

## Model
- `(Text)-[:tokens_by {source_version, tokens}]->(Lexical)`
- The relation is owned by Text. Its Khayyam contract is [Text_Tokens_By_Relation](protocol/text-tokens-by.kh).
- The edge stores the lexical result for one Text version and one immutable Lexical identity.
- A tokenizer/model change gets a new identity; a Text edit makes results for the previous Text_Version stale.

## Ownership
A Text token occurrence is the result of Text's modality-specific lexical segmentation. It is not automatically a Language sign occurrence; the separate Language relation is added only when interpretation under a Language's conventions establishes that mapping (the Language domain's sign-occurrence relation).

The general [Token](../../../token/token.md) concept and [Token_Identifier](../../../token/protocol/identifier.kh) live under Mind. This edge **elevates** that concept for lexical tokenization of Text; it does not redefine Token.

Text owns the retained tokenization result and its freshness rule. The Lexical produces lexical-unit occurrences and source offsets; Text resolves each exact unit spelling to the stable Text identity for that value before retaining the ordered [Text_Token](protocol/token.kh) occurrences. The current exact-value lookup is [Resolve_Lexical_Token](../../services/resolve_lexical_token/protocol/resolve-lexical-token.kh); it returns a Text_Identifier and does not create a second Lexical_Token identity. Creating a missing Text value remains a separate Text operation. Recovery sequencing is outside this abstraction slice. A Text Widget may coordinate reading Text, invoking the tokenizer, resolving Text identities, and retaining the result. Agency and other consumers read references to this result; they do not tokenize Text or own its cache. Provider prefix/KV reuse stays in the provider adaptor.

Each Text_Token occurrence is a Mind Token elevated with the exact-spelling Text identity; repeated occurrences may point to the same Text identity while retaining their own positions. Token ordinals and character start offsets are separate coordinates. The legacy Go model mentions Weight and score fields, but the active Khayyam Text_Token contract does not carry them; their producer, scale and meaning remain unresolved and must be modeled by the owner before they are reintroduced. They do not define an active semantic association metric. The legacy Go model also commented out BackLinksNumbers, which is not an active field. Provider-native numeric token codes remain mappings inside the adapter for the selected Lexical; the stored relation retains Text identity.

## Policies
- A result can be reused only for the same Text identity, Text_Version, and Lexical identity.
- A Text edit invalidates only results derived from an earlier Text_Version.
- A change to tokenizer rules or vocabulary requires a new Lexical identity.
- The stored token sequence is ordered Token occurrences that reference exact-spelling Text identities and retain source positions. Provider-specific integer codes are mappings inside the adapter for the selected Lexical.

## Articles
- https://en.wikipedia.org/wiki/Lexical_analysis

## Source
> Source: `modules/mind/language/text/edges/tokens/protocol/text-tokens-by.kh` (in code).
