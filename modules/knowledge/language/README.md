# Language

[`language.md`](language.md) defines the shared language concept.

## Core model

- [`protocol/model.kh`](protocol/model.kh) declares the shared `LanguageModel` contract.
- [`protocol/identifier.kh`](protocol/identifier.kh) declares `Language_Identifier` over the common `Identifier`.
- [`protocol/identifier.observers.kh`](protocol/identifier.observers.kh) exposes that identity to consumers.

## Optional family modules

- [Human language](../../../modules-plugable/knowledge/language/human/human.md)
- [Programming language](../../../modules-plugable/knowledge/language/programming/programming.md)
- [Musical language](../../../modules-plugable/knowledge/language/music/music.md)

These extensions add family-specific classification and concerns without creating a second Language identity. Their protocol surfaces should grow only when a family has a distinct, checkable contract; the core stays usable for a named language before its complete rules are modeled.
