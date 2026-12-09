---
Title: "Error Declaration"
Labels: Draft
Start Date: 2026-10-30
---
# Error Declaration
A rule of this repository, held for [The Error](../../error.md). It applies to software modules that declare errors. It states how a module declares its error types as content units carrying the [`error`](../../labels/Error.py) label (`Label_Error`), independent of storage layout ([Storage Model ≠ Content Model](../../../../knowledge/knowledge.md#storage-model--content-model); [No File Concept Outside the Filesystem](../../../../../modules-plugable/computer/memory/filesystem/rules/no-file-concept/no-file-concept.md#the-rule)).

## The rule
- **Each error of a module is declared as its own separate Khayyam content unit belonging to that module and carrying the [`error`](../../labels/Error.py) label (`Label_Error`), and nowhere else:** not inside a `protocol` contract, not inside a service's content unit, and not inside a realization.
- **One error per content unit — never a generic bag unit named `errors.kh` (or `errors.<locale>.kh`).** Each error type has its own content unit named for that specific error condition (for example `not-decodable` for `Error_Codec_NotDecodable` or `division-by-zero` for `Error_Number_DivisionByZero`), obeying [One Type per File](../../../../math/type/rules/one-type-per-file/one-type-per-file.md). A bag unit that groups multiple errors — or hides a single error behind a generic `errors` name — is refused.
- **Error type names carry the `Error_` prefix** (`Error_<Domain>_<Condition>`), matching [`Error_Codec_NotDecodable`](../../../../computer/codec/codec/errors/not-decodable.kh) and [`Error_Number_DivisionByZero`](../../../../math/number/errors/division-by-zero.kh).
- **A realization raises, returns, or matches an error only by the module's declared error content units** and invents no error type of its own, in any language.
- **Each error type carries its [`detail.kh`](../../../../math/type/protocol/detail.kh) methods** (`Domain`, `Summary`, `Overview`, `UserActionNote`, `DevActionNote`). An error a realization needs and the module lacks is declared as an `error`-labelled content unit first, before the code that needs it.
- **A module with no errors declares no `error`-labelled content units.**
- **Transitional tree projection.** Where a checkout projects content units onto a filesystem tree, content units carrying the `error` label are placed under the module's `errors/` directory; the directory is a storage projection, not the definition of an error declaration.

## Why it exists
An error is part of what a module says of itself; one buried inside a protocol or a Python realization cannot be found where readers and tools look for errors, and its `detail.kh` methods go unwritten. Bagging errors into a generic `errors.kh` unit hides each error's identity and breaks one-type-per-unit discipline, while naming the rule after a filesystem folder (`errors-folder`) leaked storage ontology into a domain rule (owner rulings, 2026-10-30 and 2026-12-09).

## Keep it or drop it
An organization may choose a different storage projection for its error content units and remain conformant to [The Error](../../error.md); what it may not do is attach the `error` label to content units that declare something else or hide errors inside realizations.

## What this rule does not claim
- It does not claim what an error is composed of; [The Error](../../error.md) states that.
- It does not claim how a failure is carried or accounted for; that is the [Disregarded Error rule](../disregarded-error/disregarded-error.md).
- It is enforced by no automated check this repository runs today.
