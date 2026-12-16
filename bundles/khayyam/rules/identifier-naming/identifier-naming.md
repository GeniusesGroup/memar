---
Title: "Identifier Naming"
Labels: Draft
Start Date: 2026-09-26
ID: "497336"
---
# Identifier Naming
This is the rule for the convention an organization holds its identifiers to — which script, which transliteration, which casing, and how names carry domain meaning. It is a rule of an organization, stated here because the grammar leaves the choice open: [Khayyam → Language Keyword in a Glance](../../../../modules-plugable/mind/language/programming/khayyam/khayyam.md) states what an identifier is and stops there.

## The rule
Choose names that communicate the domain concept in context. Casing and separator patterns can carry meaning in a domain. Memar accepts any casing for Type names, including short names such as `err` and `str` where their meaning is clear.
- **Domain-meaningful names**: a Variable Type name states its domain concept rather than its parent Type or implementation representation. The declaration names its own Type identity and states its inherited parent separately, so the name can express the *why* rather than the *what* ([Khayyam → Variable Type](../../../../modules/math/type-variable/type-variable.md)).
- **Model and DataModel are labels when they only classify representation.** If `Model` or `DataModel` says only that a Type/content is a representation or data representation of another domain concept, do not append that word to the Type's domain name. Keep the Type name for the concept it identifies and attach the corresponding declared Label to the Type/content where it can take Labels: [Model](../../../../modules/mind/modeling/labels/Model.py) or [DataModel](../../../../modules/mind/modeling/labels/DataModel.py). A representation category without an owner-declared Label is not made into a new naming convention by local invention.
- **Model may name an independent domain concept.** Keep `Model` as part of a Type name when the Type identifies a model as a domain entity or artifact in its own right, with an identity, purpose, scope, or lifecycle distinguishable from the represented subject. Do not retain it merely because the Type is a shape used to read, transport, persist, or render another concept. Apply [Modeling → Model Purpose and Limits](../../../../modules/mind/modeling/rules/model-purpose-and-limits/model-purpose-and-limits.md) to decide whether the proposed model is a distinct concept; the word's presence in a name is not evidence that such a concept exists.
- **DataModel names need the same concept test.** A type named `DataModel` is justified only when the domain concept is specifically a model of data with its own identity and responsibility. When the intended meaning is only “the data-bearing or representational shape of X,” name the Type for X and classify the representation with the [DataModel Label](../../../../modules/mind/modeling/labels/DataModel.py). A stored datum, schema, serialization, or table is not automatically a DataModel concept.
- **No type-redundant prefixes**: Hungarian-notation-style prefixes (`intCount`, `strName`) are unnecessary and discouraged.
- **Reusable Variable Types** have names that identify the same domain concept wherever they are used. Capsule membership refers to that declared identity.
- **Compound domain role names**: `URI_Identifier` and `Group_Identifiers` illustrate compound names whose words state the concepts being composed. `URI_Model` is an appropriate name only when it denotes an independent domain concept that is a model about URIs; it is not a pattern for naming every URI representation Type. The domain rule owns what each role composes, such as [A Domain Identifier Composes Identifier](../../../../modules/identity/identifier/rules/domain-identifier-composes-identifier/domain-identifier-composes-identifier.md).
- **Avoid generic capsule names**: names such as `Manager`, `Handler`, and `Helper` indicate missing domain specificity and are discouraged.
- **Names without package context**: a name must state its own domain meaning rather than relying on a package or directory prefix to supply missing context ([Modularity in Khayyam → Naming Without Package Context](../../../../modules/math/type-include/type-include.md#naming-without-package-context)); `ParentCommand` is preferred over `Parent` when seen alone.
- **Capsule names state domain identity.** Use a name that identifies the Capsule Type's concept, according to this bundle's naming rule.

Abstraction names that frame technical capability rather than domain concept (`Readable`, `Writable`, `Filterable`) are governed separately by the [abstraction naming heuristic rule](../abstraction-naming-heuristic/abstraction-naming-heuristic.md). Method verb-phrase shape is governed by the [method verb phrases rule](../method-verb-phrases/method-verb-phrases.md). Collision qualification is governed by the [qualified names rule](../qualified-names/qualified-names.md).

## Why it exists
Because the grammar accepts any script and any spelling the lexer can read, a convention is a choice rather than a restriction — which is exactly why it has to be a deliberate one. The state this rule replaces was the reverse: an ASCII-only repertoire and scattered "suggested conventions" written into language documents as if they were the language's, which would have made a developer writing Persian or Chinese names unable to conform to the specification and would have let organizational style drift apart from the grammar's positive claims.

A Type name is an identity claim, while a Label is a descriptive classification that may be attached to a content without becoming that content's identity. Mixing a representation category into a Type name creates a second naming scheme for a fact the Label system can carry, and makes a content rename necessary when its representational role changes. The exception is a model that the domain recognizes as an entity or artifact of its own: there the word contributes to the concept's identity rather than merely classifying another Type's shape. The [Label module](../../../../modules/knowledge/label/label.md#a-name-is-one-label) owns this distinction; this rule applies it to Type names.

## Keep it or drop it
An organization may keep any convention it likes here — ASCII only, one script, camelCase, snake_case, transliterated names — or none. Acceptance answers whether the convention fits the organization holding it, not whether it is valid; an unaccepted convention may still be the right one for the project that proposed it, and that project is expected to enforce it in its own repository.

## What this rule does not claim
- It does not claim the grammar restricts names to a script, casing, or domain vocabulary.
- It does not claim one script is better than another, or that a transliteration is a name.
- It does not claim case-sensitivity or the reservation of the seven keywords, which are the language's own.
- It does not claim a name may collide with another module's; that is the [qualified names rule](../qualified-names/qualified-names.md), independent of style.
- It does not claim utility-oriented capsule names (`Utils`, `Helpers`, `Common`) are forbidden; that is the [domain capsule naming rule](../domain-capsule-naming/domain-capsule-naming.md).
- It does not claim every Type or source-language declaration can currently carry a Label inline. Where its content representation has no Label attachment surface, it does not license a duplicate name-based registry; whether that representation should gain an attachment surface is a separate design decision.
