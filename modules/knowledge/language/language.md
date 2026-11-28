# Language

## Definition

A **Language** is an identifiable system of signs and conventions that enables structured expressions to be formed and interpreted. Its conventions constrain which expressions can be formed and how they may be interpreted. A language is the system; a sentence, program, score, diagram, or gesture may be an expression formed under it.

The definition includes human languages, programming languages, musical notation systems, and other named systems that meet the same test. It does not turn every patterned, information-bearing, or machine-readable thing into a language. A representation qualifies when it has identifiable signs and repeatable conventions that support the formation and interpretation of structured expressions; pattern alone is insufficient. In a design language, colors may serve as signs alongside layout, shape, and interaction conventions. Sound can also carry expressions formed under a musical notation or another convention-governed musical system.

## Parts of a Language

| Part | Role in the Language model | Boundary |
| --- | --- | --- |
| Sign | A distinguishable item whose use can be governed by the system's conventions. | A mark, sound, color, or shape by itself is not a language. |
| Convention | A repeatable constraint or practice governing how signs may be formed, arranged, or interpreted. | A coincidental pattern is not a convention. |
| Expression | A particular arrangement or value formed under a language's conventions. | It is an instance of use, not the language system. |
| Interpretation | Applying conventions, with any relevant context, to an expression. | Conventions can constrain interpretation without guaranteeing one unambiguous reading. |

Representation is broader than Language: something may represent a subject without being an expression in any language. A language is a convention-governed system for forming and interpreting structured expressions. Whether a representation qualifies as a language depends on its signs, repeatable conventions, and the interpretive work those conventions support, not on its medium or file format.

Rules for forming expressions are often called syntax or grammar; rules and practices for interpreting them concern semantics in the linguistic sense. They are related aspects of a language, not interchangeable concepts. Syntax alone does not establish that two languages mean the same thing, and an expression can be well-formed while its interpretation remains context-dependent or disputed. A representation may be encoded into another form for storage, transmission, or processing; that conversion alone does not make the encoded form a language.

## Identity and membership

- A `Language` has one stable identity in the Language domain. The core protocol declares `Language_Identifier`, backed by Memar's common identity, at [`protocol/identifier.kh`](protocol/identifier.kh).
- That identifier belongs to the language system, not to an utterance, document, source file, score, or channel that uses it.
- A language can be recorded before its complete rules, history, or implementations are modeled. Identifying it says that the system has a stable referent; it does not certify every claim about its scope.
- Optional family modules classify or extend a language using the same core identity. A language can belong to more than one family. Family membership does not create a second Language identity.
- A family may later need its own identifier for a family-specific entity or an external standard. Such an identifier is distinct from the shared identity of the language and is introduced only when the family has a concrete need for it.

This gives the model a low-friction start: name a candidate language and give it a stable identifier, then add family membership when there is enough evidence. The threshold stays meaningful because the candidate still needs to be a sign system with repeatable conventions for forming or interpreting expressions; an isolated symbol, file format, or collection of data does not qualify by name alone.

## Core model contract

`LanguageModel` is the shared protocol for a retained Language record. It composes `Observer_Language_Identifier`, so every consumer refers to the same Language identity rather than inventing a family-specific or text-specific identifier. This is the complete core contract at this stage: the ability to identify a language is common across families, while the forms of signs, conventions, expressions, and interpretation vary by family and by individual language.

The protocol intentionally does not store a universal grammar, sign inventory, expression, or interpretation. Those are not common fields with one stable shape across human, programming, musical, and visual systems. A language can therefore be identified before its rules are fully modeled. A later capability may add a protocol only when it has a distinct responsibility or a checkable contract; a family name alone does not justify a wrapper around `LanguageModel`.

## Membership and Extension

The core identity can be classified by optional language-family modules without introducing a second identity. A family adds only the distinctions its own members require. Family membership is classification, not proof that all members have identical signs, conventions, or interpretation. A candidate family or a particular language can be named before its full rule set is modeled; its membership remains revisable as evidence about its conventions is gathered.

Human communication, programming, music, visual design, mathematics, and other structured practices provide candidates to examine. Each candidate must meet the same test: identifiable signs and repeatable conventions that support forming and interpreting structured expressions. A notation, format, style, data structure, or patterned signal is not promoted to Language by its name alone.

## Current implementation

The shared [`Language_Identifier`](protocol/identifier.kh) composes the common `Identifier`; its observer contract is [`Observer_Language_Identifier`](protocol/identifier.observers.kh). [`LanguageModel`](protocol/model.kh) is the core model contract and exposes that identity without introducing family-specific fields. A domain that owns an expression or other record owns its relation to Language; Language does not import those domains or claim their records. Family-specific concerns stay in optional modules; the core declares no family-specific errors.
