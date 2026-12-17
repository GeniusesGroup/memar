# Language

## Abstract

A **language** is a repeatable system of signs and conventions shared within a bounded practice, through which structured expressions can be formed and interpreted. The practice may be social, institutional, or computational; its conventions need not be public or human-readable. The system can outlast any one expression; an expression is one use of it. A language is therefore neither a particular sentence, score, diagram, or gesture nor the physical or digital carrier on which one appears. A Language_Identifier names a particular convention-governed system or profile, not every practice called by the same natural-language name; Persian or English may each have several distinct language identities for dialects, orthographies, historical forms, or other convention sets. Language belongs in Mind as an abstraction for signs, language-governed lexical distinctions, conventions, and expression structures used and interpreted in cognitive processes; it is not a mandatory processing stage for every Mind. A Language owns the conventions that determine which distinctions count as Signs and how they participate in expressions; written recognition is supplied by the written-form capability. Modality owners supply carrier values and their coordinate systems.

## Motivation

In ordinary conversation, *language* often stands for the human tongues most familiar to the speaker. That shortcut hides a more general structure. Mathematical notation, programming languages, musical notation, and designed symbol systems can also organize signs under conventions so that people or machines can form and interpret expressions.

Recognizing this shared structure does not make these practices interchangeable. A programming language has operational rules that a conversational language does not; musical notation constrains a score in ways that colors in an interface do not. The general concept is useful because it lets us compare the right properties while preserving the differences that give each system its character.

## The parts that make a language

### Sign

A **sign** is a distinguishable unit that a language treats as significant. Its identity is not the same as one particular appearance, sound, gesture, or mark. The same sign may have several realizations, and similar realizations may stand for different signs under different conventions. A language can use signs and expressions of another language to carry its own signs. A written sign may use several marks, and a visual sign may use a spatial arrangement of pixels. Pixels become signs at a level where conventions give their distinctions a role. Physical light carries the image without automatically forming a language of photons.

An occurrence of a sign is one use of it in an expression. The distinction matters: a sign can be reused in many expressions, and the same sign can occur more than once in one expression. A written sign can take several marks to represent it; some signs have no written form at all. Sign is independently identified; language membership is a relation between one Language identity and one Sign identity, represented by the Language_Has_Sign edge. The Language_Identifier identifies the profile. Membership is represented independently of the Language value, so a large sign set need not be embedded in each request.

A unit produced by a segmentation or encoding process is not automatically a Sign. It is a Sign when a particular Language's conventions use it as a distinguishable unit in forming or interpreting expressions. This applies to written marks, spoken spans, internal codes, and byte groups: their being countable, assigned an identifier, or useful to a processor does not establish sign status. A code interpreted under a convention-governed instruction system may be a Sign; an arbitrary fixed-size byte block is not one merely because a processor groups it. Language-governed recognition applies the selected Language's conventions to source supplied by the modality owner, preserving that owner's coordinate system. Carrier-specific reading and segmentation do not create a second Language concept. If no Sign mapping is established, the source may remain unresolved.

A Sign identity and one occurrence of it are distinct. One Sign may occur many times in an expression and may have different realizations in different carriers. A Sign_Occurrence identifies the use and its Sign. A Language_Expression contains occurrence identifiers; Expression_Sign_Relation connects two occurrences within that expression under a Convention. A carrier-specific relation can record a source span, sound interval, gesture region, or other evidence. Written Form records text-specific realization. Relations may be many-to-many and depend on context.

### Convention

A **convention** is a repeatable regularity that participants use to recognize signs, combine them, distinguish acceptable from unacceptable forms, or interpret an expression. Conventions may be formal and explicit, as in a programming language specification, or learned through shared practice. They need not settle every possible interpretation.

A language can contain several kinds of convention at once: which forms count as signs, how signs may be arranged, what an arrangement denotes, and how context changes its force. The conventions are part of the system; they are not the same thing as the people, machines, or procedures that apply them.

`HasSign` and `UsesConvention` query the membership expressed by Language_Has_Sign and Language_Uses_Convention. A valid identifier absent from a complete profile view yields false. An invalid identifier, unavailable view or incomplete lookup returns an error, with no usable Boolean result. These queries do not recognize a source or select a sense. The written capability supplies recognition over a checked character extent.

The relation contracts carry domain identifiers. They do not themselves compose Graph_Edge, and Language does not compose Graph_Node. A graph-backed realization must explicitly bind the selected Graph, map the domain identities to its node identities, identify the relation predicate and establish that the queried view is complete. A missing mapping or an unavailable or partial view cannot establish a negative answer. Another realization may use a complete indexed profile without a Graph. The contracts do not promise a snapshot across separate calls.

The Python [Language realization](language.py) captures the target identifiers of complete, consistently supplied Language_Has_Sign and Language_Uses_Convention relation sets. It rejects relations belonging to another Language and uninitialized identifiers. The caller supplies the complete view at construction; the realization does not acquire a Graph or establish completeness of an external store. Create another value for a changed view. Python uses the shared IdentifierValue representation, so callers must supply identifiers in their declared domains. Equal values from different domains cannot be distinguished by this realization. The [membership tests](tests/language.py) exercise this realization.

### Written recognition

[Written Language](/modules-plugable/mind/language/written-form/protocol/written-language.kh) adds recognition over a checked CharacterRun_Extent to a Language. [Written Lexer](/modules-plugable/mind/language/written-form/services/lexer/lexer.md) reconciles the selected written profiles before paging. Offset and Limit count accepted occurrences. Other carriers retain their own source coordinates and recognition contracts. A Language need not have a written form.

### Expression

An **expression** is a structured use of signs under a language's conventions. It is not necessarily a line of text. Its parts may be ordered in time, arranged in space, nested, or connected by a structure particular to the language. A linear string is one possible form, not the universal shape of expression.

Expressions can be incomplete, ambiguous, novel, or even malformed. These cases do not erase the language; the language supplies the conventions by which participants can recognize the attempt and judge what it does or does not express.

## Language, meaning, and communication

Conventions make interpretation possible, but they do not guarantee one fixed meaning for every expression. A sign or expression can be ambiguous; context, shared history, purpose, and the interpreter's knowledge can affect what is understood. Two people can use the same language and still disagree about an expression, and the same idea can require different expressions in different languages.

Language describes shared signs and conventions; perceiving an expression, understanding it, and deciding what a speaker meant are acts performed by an interpreter in a situation. Those acts depend on the language without being parts of the language itself.

Language is a means for making thought or information available in a shareable form. In communication, it helps one participant form an expression another can interpret. It is not the thought itself, and it does not ensure that the receiver reconstructs the sender's intention. Communication depends on enough alignment in conventions and context for an interpretation to be reached.

Calling language a *medium* is understandable in everyday speech, but it blurs two roles. Language is the conventional system that organizes signs and expressions; a carrier or channel is what bears a particular realization. The same language can be realized through different carriers, and the same carrier can contain expressions from different languages.

## Language and its realization

### Written forms and character representations

[Written Form](/modules-plugable/mind/language/written-form/README.md) relates a Language and Sign to a CharacterRun. [Lexer](/modules-plugable/mind/language/written-form/services/lexer/lexer.md) coordinates recognition under the selected Languages. These contracts use [Character](/modules/mind/language/character/character.md) and its run and position contracts. [String](/modules/mind/language/string/protocol/string.kh) provides operations on sequences of characters. [Harf](/modules-plugable/mind/language/harf/harf.md) defines one encoding of characters. These representations can also carry material whose Signs have yet to be identified.

A written sequence, a spoken signal, a signed movement, and a spatial arrangement can each realize an expression. None is automatically a language by itself. A written passage is an expression when some language's conventions organize it; an arbitrary sequence of marks does not become a language merely because it can be stored or transmitted.

The same distinction answers whether *text* is a language: a text is a value or representation, not the system that gives signs and expressions their conventions. A particular text can itself be an expression formed under a language; it can also contain another representation or marks that have not been interpreted as an expression. The language is the system under which an expression is formed and read, not the written value alone. Likewise, a color palette is not automatically a design language; it participates in one when shared conventions let its signs and arrangements be interpreted consistently.

A patterned practice may resemble speech or notation without being a Language, while a small or non-written practice may qualify. The distinction turns on whether its signs, conventions, and expressions form the repeatable interpretive system described here. [Language Qualification](rules/language-qualification/language-qualification.md) states the examination for applying this boundary to a candidate.

## Families of language

Human languages can be spoken, signed, written, or used across several forms; writing is not a requirement for being a human language. Programming languages use conventions that determine which expressions count as programs and what computations those programs specify. Mathematical systems organize signs for expressing relations and operations. Musical notation systems organize marks and relations into scores, while music as a whole also includes practices that do not reduce to notation. Design languages use visual signs and arrangement conventions when those conventions support shared interpretation.

These examples share a useful abstraction, not a single grammar or a single kind of meaning. Each family adds its own questions: what counts as a valid expression, how signs are realized, who or what interprets them, and how stable the conventions are. A candidate may be named before every one of its rules is understood; classification remains revisable as those rules become clearer.

## What the distinction lets us see

Once language is separated from its most familiar examples, a model can ask about signs, expression structure, and conventions across domains without mistaking a carrier for the system it carries. It also becomes possible to ask carefully whether a new patterned practice is a language, instead of deciding from its name, its medium, or its resemblance to human speech.
