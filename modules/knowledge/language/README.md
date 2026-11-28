# Language

[`language.md`](language.md) defines the shared language concept.

## Core model

- [`protocol/model.kh`](protocol/model.kh) declares the shared `LanguageModel` contract.
- [`protocol/identifier.kh`](protocol/identifier.kh) declares `Language_Identifier` over the common `Identifier`.
- [`protocol/identifier.observers.kh`](protocol/identifier.observers.kh) exposes that identity to consumers.
- [`protocol/sign-model.kh`](protocol/sign-model.kh) and [`protocol/convention-model.kh`](protocol/convention-model.kh) declare the independently identifiable building blocks.
- [`protocol/expression-model.kh`](protocol/expression-model.kh) declares independently identifiable expressions; [`protocol/language-expression.kh`](protocol/language-expression.kh) relates each expression to its language.
- [`protocol/language-sign.kh`](protocol/language-sign.kh) and [`protocol/language-convention.kh`](protocol/language-convention.kh) model membership as relations between language, sign, and convention identities.
- Optional [`written-form`](../../../modules-plugable/knowledge/language/written-form/README.md) relates a sign to a `CharacterRun`; it does not equate a sign with a computer character.

## Optional family modules

- [Human language](../../../modules-plugable/knowledge/language/human/human.md)
- [Programming language](../../../modules-plugable/knowledge/language/programming/programming.md)
- [Musical language](../../../modules-plugable/knowledge/language/music/music.md)

These extensions classify the same shared `LanguageModel` with family-specific types: [`Human_Language`](../../../modules-plugable/knowledge/language/human/protocol/human-language.kh), [`Programming_Language`](../../../modules-plugable/knowledge/language/programming/protocol/programming-language.kh), and [`Musical_Language`](../../../modules-plugable/knowledge/language/music/protocol/musical-language.kh). Each retains the core Language identity and can compose with additional family protocols as those contracts are modeled.
