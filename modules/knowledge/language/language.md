# Language

## Definition

A **Language** is an identifiable system of signs and conventions through which expressions can be formed and interpreted. Its signs and rules constrain how a structure can be expressed and how an expression can be read. A language is the system; a sentence, program, score, diagram, or gesture is an expression that may use it.

The definition includes human languages, programming languages, musical notation systems, and other named systems that meet the same test. It does not turn every patterned or information-bearing thing into a language. A color is not a language by itself; a named design language may use colors alongside layout, shape, and interaction conventions. A sound is not automatically a language; a musical notation or a convention-governed musical system may be one.

## Identity and membership

- A `Language` has one stable identity in the Language domain. The core protocol declares `Language_Identifier`, backed by Memar's common identity, at [`protocol/identifier.kh`](protocol/identifier.kh).
- That identifier belongs to the language system, not to an utterance, document, source file, score, or channel that uses it.
- A language can be recorded before its complete rules, history, or implementations are modeled. Identifying it says that the system has a stable referent; it does not certify every claim about its scope.
- Optional family modules classify or extend a language using the same core identity. A language can belong to more than one family. Family membership does not create a second Language identity.
- A family may later need its own identifier for a family-specific entity or an external standard. Such an identifier is distinct from the shared identity of the language and is introduced only when the family has a concrete need for it.

This gives the model a low-friction start: name a candidate language and give it a stable identifier, then add family membership when there is enough evidence. The threshold stays meaningful because the candidate still needs to be a sign system with repeatable conventions for forming or interpreting expressions; an isolated symbol, file format, or collection of data does not qualify by name alone.

## Language, Text, Content, and medium

| Concept | What it is | What it is not |
| --- | --- | --- |
| Language | The system used to form and interpret expressions. | A particular message, document, code file, or recording. |
| Text | A human-readable value expressed in a human language. A text can be one expression among many. | The language that gives the value its conventions. |
| Content | A conceptual model of what a content item means, independent of its authoring syntax. Content may refer to Text through `has_text`. | A language just because it can be authored using HTML, Markdown, prose, or another syntax. |
| Medium | The physical or digital carrier of an expression, such as paper, sound, pixels, or a file. | The sign system carried through it. |

One Content may have text in one or more human languages; a Text may be one representation of that Content. A medium can carry expressions from many languages, and one language can be expressed through several media. These are relations among distinct concerns, not competing names for the same thing.

## Optional language families

The core identity is extended by optional modules under `modules-plugable/knowledge/language/`:

- [Human Language](../../../modules-plugable/knowledge/language/human/human.md) covers languages used by people, including spoken, signed, and written languages. The human module adds human-specific concerns without owning Text values.
- [Programming Language](../../../modules-plugable/knowledge/language/programming/programming.md) covers named systems used to express programs or computations. Source code is an expression in a programming language; parsing and execution belong to other responsibilities.
- [Musical Language](../../../modules-plugable/knowledge/language/music/music.md) covers identified systems for representing or interpreting musical structure. A composition, performance, or recording is not itself the system.

These are initial families, not an exhaustive taxonomy. A candidate is added when its conventions support the definition above. Some candidates may remain undecided while their boundaries are studied; the model does not need to promote every notation, format, style, or visual convention immediately.

## Relation to AI

Language and Artificial Intelligence answer different questions. Language describes a system of signs and conventions. AI describes artificial systems and methods intended to perform capabilities associated with intelligence. An AI transform may interpret or produce expressions in a language, as well as work with images, audio, structured data, or other Content. AI is not a language family, and a language does not require AI to exist or be used.

The `Language` word in `LLM` names a prominent modeling and training interface; it does not make an LLM a natural-language-only system. Programming languages, markup, structured data, and other patterned inputs can also be processed. Their conventions and learning requirements differ, so shared structure should not be mistaken for identical competence.

See the core [AI model](../../ai/ai.md) and its optional [Content transform](../../../modules-plugable/knowledge/ai/ai.md).

## Current implementation

The shared `Language_Identifier` and its observer contract now live in this core module. Text, Question, Software, and Instance-of protocols refer to that core identity. Human-specific error types are under the optional [human-language module](../../../modules-plugable/knowledge/language/human/human.md); its classification can grow without forcing kernel modules to depend on a pluggable module.
