# Language

## Definition

A **Language** is an identifiable system of signs and conventions that enables structured expressions to be formed and interpreted. Its conventions constrain which expressions can be formed and how they may be interpreted. A language is the system; a sentence, program, score, diagram, or gesture may be an expression formed under it.

The definition includes human languages, programming languages, musical notation systems, and other named systems that meet the same test. It does not turn every patterned, information-bearing, or machine-readable thing into a language. A representation qualifies when it has identifiable signs and repeatable conventions that support the formation and interpretation of structured expressions; pattern alone is insufficient. In a design language, colors may serve as signs alongside layout, shape, and interaction conventions. Sound can also carry expressions formed under a musical notation or another convention-governed musical system.

## Model surface

The core model is declared by [`LanguageModel`](protocol/model.kh), [`SignModel`](protocol/sign-model.kh), [`ConventionModel`](protocol/convention-model.kh), and [`ExpressionModel`](protocol/expression-model.kh). [`Language_Sign`](protocol/language-sign.kh), [`Language_Convention`](protocol/language-convention.kh), and [`Language_Expression`](protocol/language-expression.kh) state which signs, conventions, and expressions relate to a language. Textual forms use the optional [`Sign_Written_Form`](../../../modules-plugable/knowledge/language/written-form/protocol/sign-written-form.kh), which represents a sign with a `CharacterRun` rather than equating a semantic sign with one computer `Character`.

## Identity and membership

- A `Language` has one stable identity in the Language domain. The core protocol declares `Language_Identifier`, backed by Memar's common identity, at [`protocol/identifier.kh`](protocol/identifier.kh).
- That identifier belongs to the language system, not to an utterance, document, source file, score, or channel that uses it.
- A language can be recorded before its complete rules, history, or implementations are modeled. Identifying it says that the system has a stable referent; it does not certify every claim about its scope.
- Optional family modules classify or extend a language using the same core identity. A language can belong to more than one family. Family membership does not create a second Language identity.
- A family may later need its own identifier for a family-specific entity or an external standard. Such an identifier is distinct from the shared identity of the language and is introduced only when the family has a concrete need for it.

This gives the model a low-friction start: name a candidate language and give it a stable identifier, then add family membership when there is enough evidence. The threshold stays meaningful because the candidate still needs to be a sign system with repeatable conventions for forming or interpreting expressions; an isolated symbol, file format, or collection of data does not qualify by name alone.

## Membership and Extension

The core identity can be classified by optional language-family modules without introducing a second identity. A family adds only the distinctions its own members require. Family membership is classification, not proof that all members have identical signs, conventions, or interpretation. A candidate family or a particular language can be named before its full rule set is modeled; its membership remains revisable as evidence about its conventions is gathered.

Human communication, programming, music, visual design, mathematics, and other structured practices provide candidates to examine. Each candidate must meet the same test: identifiable signs and repeatable conventions that support forming and interpreting structured expressions. A notation, format, style, data structure, or patterned signal is not promoted to Language by its name alone.

## Current implementation

The shared [`Language_Identifier`](protocol/identifier.kh) composes the common `Identifier`; its observer contract is [`Observer_Language_Identifier`](protocol/identifier.observers.kh). `LanguageModel` exposes identity and the Sign, Convention, and Expression collections. The [Text language edge](../text/edges/language/language.md) associates a textual value with the same identity; textual and other media remain owned by their respective domains.
