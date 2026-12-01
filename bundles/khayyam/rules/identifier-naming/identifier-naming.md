---
Title: "Identifier Naming"
Labels: Draft
Start Date: 2026-09-26
ID: "497336"
---
# Identifier Naming
This is the rule for the convention an organization holds its identifiers to — which script, which transliteration, which casing, and how names carry domain meaning. It is a rule of an organization, stated here because the grammar leaves the choice open: [Khayyam → Language Keyword in a Glance](../../../../modules/computer/khayyam/khayyam.md#language-keyword-in-a-glance) states what an identifier is and stops there.

## The rule
The grammar's identifier admits any script; this repository holds itself to the conventions below. An organization may state different conventions, or none.

- **PascalCase** for Type names, including Capsule, Abstraction, Method, and Variable Type names.
- **Domain-meaningful names**: a Variable Type name states its domain concept rather than its parent Type or implementation representation. The declaration names its own Type identity and states its inherited parent separately, so the name can express the *why* rather than the *what* ([Khayyam → Variable Type](../../../../modules/computer/khayyam/khayyam.md#variable-type-vr)).
- **No type-redundant prefixes**: Hungarian-notation-style prefixes (`intCount`, `strName`) are unnecessary and discouraged.
- **Reusable Variable Types** use PascalCase (for example, `Task_Identifier`); Capsule membership refers to the Variable Type name rather than introducing a runtime variable name.
- **Compound domain role names**: when a Type is a domain subject plus a fixed role word (`Identifier`, `Identifiers`, `Model`), write two PascalCase words joined by `_`: `URI_Identifier`, `URI_Model`, `Group_Identifiers`. Do not glue them (`URIModel`) and do not reverse them (`Identifier_URI`, `Model_URI`). What each role composes is owned by its domain rule (for Identifier, [A Domain Identifier Composes Identifier](../../../../modules/identity/identifier/rules/domain-identifier-composes-identifier/domain-identifier-composes-identifier.md)); this clause only fixes the spelling shape.
- **Avoid generic capsule names**: names such as `Manager`, `Handler`, and `Helper` indicate missing domain specificity and are discouraged.
- **Names without package context**: a name must state its own domain meaning rather than relying on a package or directory prefix to supply missing context ([Modularity in Khayyam → Naming Without Package Context](../../../../modules/computer/khayyam/modularity/modularity.md#naming-without-package-context)); `ParentCommand` is preferred over `Parent` when seen alone.
- **No throwaway capsule names**: a single-use capsule created only to avoid closure syntax must still receive a domain-meaningful name; a badly named throwaway capsule is a naming-convention concern, not a reason to add closure syntax ([Encapsulation in Khayyam → Closures as Implicit Capsule Syntax](../../../../modules/computer/khayyam/encapsulation/encapsulation.md#closures-as-implicit-capsule-syntax)).

Abstraction names that frame technical capability rather than domain concept (`Readable`, `Writable`, `Filterable`) are governed separately by the [abstraction naming heuristic rule](../abstraction-naming-heuristic/abstraction-naming-heuristic.md). Method verb-phrase shape is governed by the [method verb phrases rule](../method-verb-phrases/method-verb-phrases.md). Collision qualification is governed by the [qualified names rule](../qualified-names/qualified-names.md).

## Why it exists
Because the grammar accepts any script and any spelling the lexer can read, a convention is a choice rather than a restriction — which is exactly why it has to be a deliberate one. The state this rule replaces was the reverse: an ASCII-only repertoire and scattered "suggested conventions" written into language documents as if they were the language's, which would have made a developer writing Persian or Chinese names unable to conform to the specification and would have let organizational style drift apart from the grammar's positive claims.

## Keep it or drop it
An organization may keep any convention it likes here — ASCII only, one script, camelCase, snake_case, transliterated names — or none. Acceptance answers whether the convention fits the organization holding it, not whether it is valid; an unaccepted convention may still be the right one for the project that proposed it, and that project is expected to enforce it in its own repository.

## What this rule does not claim
- It does not claim the grammar restricts names to a script, casing, or domain vocabulary.
- It does not claim one script is better than another, or that a transliteration is a name.
- It does not claim case-sensitivity or the reservation of the seven keywords, which are the language's own.
- It does not claim a name may collide with another module's; that is the [qualified names rule](../qualified-names/qualified-names.md), independent of style.
- It does not claim utility-oriented capsule names (`Utils`, `Helpers`, `Common`) are forbidden; that is the [domain capsule naming rule](../domain-capsule-naming/domain-capsule-naming.md).
