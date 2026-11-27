# Language

## Definition

A **Language** is an identifiable system of signs and conventions that enables structured expressions to be formed and interpreted. Its conventions constrain which expressions can be formed and how they may be interpreted. A language is the system; a sentence, program, score, diagram, or gesture may be an expression formed under it.

The definition includes human languages, programming languages, musical notation systems, and other named systems that meet the same test. It does not turn every patterned, information-bearing, or machine-readable thing into a language. A representation qualifies when it has identifiable signs and repeatable conventions that support the formation and interpretation of structured expressions; pattern alone is insufficient. A color is not a language by itself; a named design language may use colors alongside layout, shape, and interaction conventions. A sound is not automatically a language; a musical notation or a convention-governed musical system may be one.

## Language and representation

Representation is broader than Language. A model, state, image, signal, or data structure may represent something without being an expression in a language. A language is one kind of convention-governed system for forming and interpreting structured representations. An expression is not the language itself: it is a particular arrangement or value formed under a language's conventions. Whether a representation qualifies as a language depends on those conventions and the interpretive work they support, not on the name of its medium or file format.

Language conventions may constrain both form and interpretation, but they do not make every expression unambiguous or give the language ownership of everything an expression refers to. Interpretation depends on the conventions in use and may also depend on a context and an interpreter. The concepts, objects, or content an expression concerns remain owned by their respective domains. In particular, Content owns its conceptual model; Language relates expressions to the conventions under which they can be read, written, or otherwise interpreted.

Rules for forming expressions are often called syntax or grammar; rules and practices for interpreting them concern semantics in the linguistic sense. These are related aspects of a language, not interchangeable concepts. Syntax alone does not establish that two languages mean the same thing, and an expression can be well-formed while its interpretation remains context-dependent or disputed. Content's use of *semantic information* has a different, explicitly defined scope ([Content → Semantic](../content/content.md#semantic-definition-and-scope)).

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
| Language | A convention-governed system for forming and interpreting structured expressions. | A particular message, document, code file, score, or recording. |
| Expression | A particular value or arrangement formed under a language's conventions; it may be represented in text, sound, images, or another medium. | The language system, its medium, or necessarily a communicative message. |
| Representation | Something that stands for or models something for a system or purpose. It may be an expression in a language. | Necessarily a language: many models, states, signals, and data structures are representations without being languages. |
| Text | A human-readable textual value. It may express natural language, source code, notation, or other material, and may be one representation of Content. | A language system; the conventions of a language; or all forms of expression. |
| Content | A conceptual model independent of its authoring syntax. Content may relate to Text through `has_text`. | A language merely because it can be authored using HTML, Markdown, prose, or another syntax. |
| Medium | The physical or digital carrier through which an expression or representation is available, such as paper, sound, pixels, or a file. | The sign system or conventions carried through it. |
| Encoding | A mapping that represents values in another form for storage, transmission, or processing; tokenization is one possible processing step. | A language merely because its output is structured or machine-readable. |

One Content may relate to Text values in one or more human languages; a Text may also be source code or another textual expression and need not be a human-language text. A medium can carry expressions from many languages, and one language can be expressed through several media. Encoding can change the representation used to store or process an expression without changing which language's conventions formed it. These are relations among distinct concerns, not competing names for the same thing. The [Text module](../text/text.md) owns textual values and their storage-facing structure; this module owns Language identity and the shared language model.

## Optional language families

The core identity is extended by optional modules under `modules-plugable/knowledge/language/`:

- [Human Language](../../../modules-plugable/knowledge/language/human/human.md) covers languages used by people, including spoken, signed, and written languages. The human module adds human-specific concerns without owning Text values.
- [Programming Language](../../../modules-plugable/knowledge/language/programming/programming.md) covers named systems used to express programs or computations. Source code is an expression in a programming language; parsing and execution belong to other responsibilities.
- [Musical Language](../../../modules-plugable/knowledge/language/music/music.md) covers identified systems for representing or interpreting musical structure. A composition, performance, or recording is not itself the system.

These are initial families, not an exhaustive taxonomy. A candidate is added when its conventions support the definition above. Some candidates may remain undecided while their boundaries are studied; the model does not need to promote every notation, format, style, or visual convention immediately.

## Relation to AI

Language and Artificial Intelligence answer different questions. Language describes a system of signs and conventions. AI describes artificial systems and methods intended to perform capabilities associated with intelligence. An AI system may process or produce expressions in a language, as well as work with images, audio, structured data, or other Content. AI is not a language family, and a language does not require AI to exist or be used.

The `Language` word in `LLM` names a prominent modeling and training interface; it does not mean that the model is limited to human languages or that every input it accepts is a language. Programming languages and markup are languages when they meet this module's criterion. Structured data may be processed without itself being a language. An input may also pass through tokenization or another encoding before model processing; that representation step does not determine the input's language or guarantee its interpretation. Model competence is specific to the training, representation, and task, so shared structure should not be mistaken for identical competence.

Language is also distinct from cognition. [Cognition](../cognition/cognition.md) owns the processes and cognitive material involved in perception, attention, memory, learning, and thinking. A language can structure expressions that cognitive systems exchange or process, but it is neither the cognitive material itself nor any one of those processes. A system's internal representation may differ from the language of an external expression.

See the core [AI model](../ai/ai.md) and its optional [Content transform](../../../modules-plugable/knowledge/ai/ai.md).

## Current implementation

The shared `Language_Identifier` and its observer contract now live in this core module. Text, Question, Software, and Instance-of protocols refer to that core identity. Human-specific error types are under the optional [human-language module](../../../modules-plugable/knowledge/language/human/human.md); its classification can grow without forcing kernel modules to depend on a pluggable module.
