# Abstraction Leakage
A rule held for [System](../../system.md), for selecting and using an abstraction whose omissions can affect a decision.

## The rule
- **Select an abstraction for a stated purpose, and identify what information it hides relative to that purpose.** An abstraction useful for one decision may be useless or misleading for another.
- **Do not treat omitted information as absent from reality.** It may continue to affect the System's behavior even when the abstraction does not represent it.
- **Examine how an abstraction may leak when the hidden information becomes relevant.** A database abstraction that hides concurrency semantics can leak when transactions conflict; a network abstraction that hides latency and failure can leak when the network partitions; an organizational abstraction that hides team communication patterns can leak when coordination fails.
- **Prefer an abstraction whose leakage is predictable and well understood over one that appears clean but fails catastrophically when its hidden complexity matters.** Document the relevant leakage and take it into account in the decisions that use the abstraction.
- **Distinguish purposive abstraction from structural limits of an observing System.** A person may deliberately omit information already available to them, but cannot include information their perceptual or analytical Structure never made available.

## Why it exists
Abstractions reduce complexity by preserving relevant information and omitting other information, but omission does not stop that information from affecting behavior. The omitted complexity can return at exactly the point where a decision depends on it. Observers also have structural limitations before they choose what to omit: a human eye cannot register wavelengths outside its responsive range. Recognizing both kinds of boundary keeps a representation useful without mistaking it for unmediated access to its subject.
