# Text tokenization
Lexical tokenization is conversion of a text into (semantically or syntactically) meaningful lexical tokens belonging to categories defined by a "lexer" program. In case of a natural language, those categories include nouns, verbs, adjectives, punctuations etc.

## Articles
- https://en.wikipedia.org/wiki/Lexical_analysis

## Model
- `(Text)-[:tokens_by {source_version, tokens}]->(Lexical_Model)`
- The relation is owned by Text. Its Khayyam contract is [Text_Tokens_By_Relation](protocol/text-tokens-by.kh).
- The edge stores the lexical result for one Text version and one immutable Lexical_Model identity.
- A tokenizer/model change gets a new identity; a Text edit makes results for the previous Text_Version stale.

## Ownership

The general [Token](../../../../mind/token/token.md) concept and [Token_Identifier](../../../../mind/token/protocol/identifier.kh) live under Mind. This edge **elevates** that concept for lexical tokenization of Text; it does not redefine Token.

Text owns the retained tokenization result and its freshness rule. The Lexical_Model produces lexical-unit occurrences and source offsets; Text resolves each exact unit spelling to the stable Text identity for that value before retaining the ordered [Text_Token](protocol/token.kh) occurrences. The current exact-value lookup is [Resolve_Lexical_Token](../../services/resolve_lexical_token/protocol/resolve-lexical-token.kh); it returns a Text_Identifier and does not create a second Lexical_Token identity. Creating a missing Text value remains a separate Text operation. Recovery sequencing is outside this abstraction slice. A Text Widget may coordinate reading Text, invoking the tokenizer, resolving Text identities, and retaining the result. Agency and other consumers read references to this result; they do not tokenize Text or own its cache. Provider prefix/KV reuse stays in the provider adaptor.

Each Text_Token occurrence is a Mind Token elevated with the exact-spelling Text identity; repeated occurrences may point to the same Text identity while retaining their own positions. Token ordinals and character start offsets are separate coordinates. The legacy Weight and score fields remain on Text_Token, with their producer, scale and meaning left unspecified; the commented BackLinksNumbers entry is not a declared field. Provider-native numeric token codes are adaptor details and never replace Text identity in this relation.

## Policies
- A result can be reused only for the same Text identity, Text_Version, and Lexical_Model identity.
- A Text edit invalidates only results derived from an earlier Text_Version.
- A change to tokenizer rules or vocabulary requires a new Lexical_Model identity.
- The stored token sequence is ordered Token occurrences that reference exact-spelling Text identities and retain source positions. It is not a sequence of provider-specific integer codes; those codes are adaptor mappings for the selected Lexical_Model.

## Articles
- https://en.wikipedia.org/wiki/Lexical_analysis

## Source
> Source: `modules/knowledge/text/edges/tokens/protocol/text-tokens-by.kh` (in code).
