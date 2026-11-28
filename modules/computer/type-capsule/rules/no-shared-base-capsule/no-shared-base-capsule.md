---
Title: "No Shared Base Capsule"
Start Date: 2026-10-18
ID: 497872
---
# No Shared Base Capsule
This rule is a governance rule of this repository, recorded on the owner's ruling of 2026-10-18 (session 20261018-T095710Z-4380) so that it is not forgotten when `.kh` sources are ported from the Go residue.

## The rule
**Inheritance exists only between abstractions, and never between capsules.** A capsule that satisfies an abstraction writes every method of it itself. Therefore:
- A shared base type that a concrete capsule is meant to embed, extend or start from is not written. A type whose only purpose is to hand its methods to the capsules that embed it is the thing excluded, whatever it is named.
- A capsule never declares that it takes behavior from another capsule. Satisfaction is structural and deliberate satisfaction is composition and explicit delegation ([Abstraction → What You Cannot Do](../../../../../modules/computer/khayyam/abstraction/abstraction.md#what-you-cannot-do)).
- A requirement that capsules share is stated once as an abstraction, composed by listing abstractions inside another abstraction's block, with no behavior inherited ([Abstraction](../../../../../modules/computer/khayyam/abstraction/abstraction.md)).
- Where several capsules need the same behavior, each delegates explicitly, in one line, to an ordinary capsule that is not a base for them. Where the behavior is boilerplate, it is generated for each capsule, not shared by embedding.

## Why
The language gives a capsule the sole responsibility for its own state and behavior ([Encapsulation → Sovereign Encapsulation](../../../../../modules/computer/khayyam/encapsulation/encapsulation.md#sovereign-encapsulation)), and keeps abstractions pure specification so that no behavior is routed implicitly ([Abstraction](../../../../../modules/computer/khayyam/abstraction/abstraction.md)). A base capsule reintroduces the implicit routing and the coupling between capsules that the language was designed to avoid, and a change to it changes every capsule that embeds it.

## What this rule finds in the sources
The `.kh` sources are the residue of an attempt to develop these ideas in another language and are neither authority nor evidence; they are listed only so the rule is applied when they are ported.
- [`modules/process/error/error.kh`](../../../../process/error/error.kh): a reusable base `Error` struct that a concrete Error capsule "MAY embed". Under this rule it is not ported. A concrete error capsule implements the Error abstraction itself.
- Files of the Go residue that embed a shared struct (for example `datatype.DataType`) follow the same treatment.
- [`protocol/life_cycle.kh`](../../protocol/life_cycle.kh) declares `Capsule_LifeCycle` as an abstraction (`ab`), which this rule allows.

## Related artifacts
| Artifact | Relation | Action |
| --- | --- | --- |
| [Abstraction](../../../../../modules/computer/khayyam/abstraction/abstraction.md) | Depends_on — pure specification, no inherited behavior | None (read) |
| [Encapsulation](../../../../../modules/computer/khayyam/encapsulation/encapsulation.md) | Depends_on — a capsule owns its behavior | None (read) |
