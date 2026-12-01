---
Title: "Abstraction in Khayyam"
Start Date: "2026-07-11"
ID: "495493"
---
# Abstraction in Khayyam
Abstractions in Khayyam occupy a conceptual space closely related to [IDL (Interface Description Language)](https://en.wikipedia.org/wiki/Interface_description_language) as used in protocol packages: both describe behavioral requirements without prescribing implementation details. A Khayyam Abstraction names the Method signatures a conforming Type must provide through its declared or inherited behavior — the language-level counterpart of a protocol's declared requirements. (The Abstraction itself is not a contract: it names required behavior, not parties, obligations, or commitments — see [Protocol vs Contract](../../../knowledge/protocol/protocol.md#protocol-vs-contract).)

This document consolidates all design decisions and resolved policies related to the `ab` (abstraction) type in Khayyam into a single authoritative document.

## Abstract
Khayyam's abstraction (`ab`) is a **pure behavioral specification** with four resolved design properties:

1. **No executable logic.** An abstraction contains no method bodies — it describes *what* is required, never supplies *how*. Default implementations (as in Rust traits or Java `default` interface methods) are explicitly rejected.
2. **Parameterized abstractions only.** An abstraction may bind type parameters and preserve them across signatures; generic capsules and generic methods are not admitted. Polymorphism classification and the limits of parameterized abstractions are documented in [Polymorphism in Khayyam](../polymorphism/polymorphism.md).
3. **Implicit structural satisfaction.** A Type satisfies an Abstraction when its available callable Methods meet every required signature. No explicit `impl` or `implements` keyword exists.
4. **No language-level intent marker.** Satisfaction stays structural. A capsule that wants its satisfaction of an abstraction to read as deliberate composes an intent abstraction into its own definition and explicitly delegates the methods the abstraction it declares requires; the check applied to it is the ordinary structural one (see *Deliberate Satisfaction Is Composed, Not Declared*).

The Type module defines Type identities, roles, and their relations; this document specifies how Khayyam's abstraction syntax and structural realization express an Abstraction contract.

## Introduction

### Motivation

#### The Problem This Document Solves
Abstractions are the primary mechanism for polymorphism and decoupled architecture in most modern systems languages. However, every major language makes different — and often conflicting — tradeoffs in how abstractions are defined, satisfied, and compiled. These tradeoffs have real, measurable consequences for developer experience, compilation strategy, and long-term code maintainability.

Khayyam needs a single, coherent abstraction model that is consistent with its core philosophy of *Grammar Atomicity*, *Zero-Magic Core*, and *Strict Separation of Concerns*. Specifically, the abstraction system must:

- **Preserve syntactic minimalism.** Keeping type parameters scoped to abstractions preserves a small grammar; extending them to capsules, methods, or containers needs its own domain justification.
- **Maintain the pure-specification invariant.** An abstraction must never silently provide behavior, as this reintroduces the implicit routing and inheritance problems that Khayyam was designed to avoid.
- **Support organizational scalability.** In large codebases, developers need tooling assistance (scaffolding, validation, proactive warnings) to work with abstractions without the language itself growing heavier.

#### Concrete Pain Points Addressed
- **Go's accidental satisfaction problem.** In Go's structural typing system, any type with matching method signatures accidentally satisfies an interface. For marker-like abstractions (e.g., a small `Error` interface), an unrelated capsule can qualify without its author ever intending this. Khayyam keeps structural satisfaction and answers this risk by composition and explicit delegation rather than by grammar — see *Deliberate Satisfaction Is Composed, Not Declared*, below.
- **Rust's `impl` ceremony.** Rust requires explicit `impl Trait for Type` declarations at every implementation site. While this eliminates accidental satisfaction, it adds boilerplate that scales linearly with the number of abstraction-capsule pairs — in tension with Khayyam's minimalism goals for the common case.
- **Java/C# generic syntax complexity.** Unbounded generic machinery can expose irrelevant implementation details; the supported abstraction parameter is retained only where signatures need one shared type relation. Khayyam limits type parameters to abstractions whose signatures need a shared type relation — see [Polymorphism in Khayyam](../polymorphism/polymorphism.md) for the full polymorphism classification and rationale.
- **Default method inheritance confusion.** Rust's default trait methods and Java's `default` interface methods silently provide behavior from an abstraction, blurring the line between specification and implementation and making the execution path harder to reason about at compile time.

## Explanation

### What Is an Abstraction in Khayyam?
Think of an Abstraction as a **behavioral specification** — a declaration of the Methods a conforming Type makes available. The Abstraction itself is inert: it has no state, no logic, and no runtime presence. It exists as a declaration of required behavior — not a contract: it creates no parties, no reciprocal obligations, and no commitments (see [Protocol vs Contract](../../../knowledge/protocol/protocol.md#protocol-vs-contract)).

When you write `tp Reader ab`, you are declaring: "There exists a concept called `Reader`. The methods it requires are defined separately. Any Type whose declared and inherited Methods provide that contract can be used where a `Reader` is required."

Khayyam treats an Abstraction as a declaration of required behavior. A Type may be used through that contract when its own or inherited Methods meet the required signatures. The Abstraction depends on this behavioral surface, not on the Type's internal structure. This keeps the contract independent of any one realization.

### Defining an Abstraction
An abstraction is defined with the `ab` subtype keyword. The required methods are defined independently, attached to the abstraction type as their receiver:

```khayyam
tp Reader ab

tp Read mt (self Reader) () (data Element, err Error)
tp Close mt (self Reader) () (err Error)

tp Element ab
tp Error ab
```

In these examples `Element` and `Error` are Abstractions — declared behavior, not concrete Type roles. Per *What You Cannot Do*, only Abstractions may appear in an Abstraction-owned method signature; a concrete Type there is invalid.

An abstraction can also **compose other abstractions** by listing them inside its block. This is Khayyam's equivalent of interface inheritance — declared requirements compose, with no behavior inherited. The Error module's `Error` is such an abstraction: its block names, one per line, the abstractions every error must also satisfy, and it is declared once, in [`error.kh`](../../../process/error/protocol/error.kh), which this document does not copy.

### Satisfying an Abstraction
A Type satisfies an Abstraction when its available callable Methods meet all required signatures. No `implements` keyword is needed. Satisfaction is judged wherever a contract requires that Abstraction, including a Variable Type parent contract or a method position.

```khayyam
tp FileHandle cp {
}

tp FileReader_Handle vr { FileHandle }
tp FileReader cp {
    FileReader_Handle
}

tp Read mt (self FileReader) () (data Element, err Error) {}
tp Close mt (self FileReader) () (err Error) {}

tp Drain mt (self Archive) (source Reader) (err Error)
archive.Drain(myFileReader)(err)
```

See *Agency Beyond Concurrency* in [Agency in Khayyam](../agency/agency.md#agency-beyond-concurrency-intentional-vs-accidental-abstraction-satisfaction) for what this design choice means read through Agency's vocabulary.

### What You Cannot Do
- You **cannot** put a method body inside an abstraction definition. Abstractions declare required behavior only.
- You **cannot** use a concrete Type as an argument or return type in an Abstraction's method signature — only other Abstractions are allowed, ensuring the specification remains implementation-agnostic.
- You **cannot** explicitly declare "I implement this abstraction" using any keyword. Satisfaction is structural; deliberate satisfaction is expressed by composition and delegation, never by grammar (*Deliberate Satisfaction Is Composed, Not Declared*).
- You **cannot** define default implementations in an abstraction. Shared behavior must use explicit delegation to an ordinary capsule.

### An Abstraction Contract and a Concrete Type
An Abstraction names a behavioral contract; a concrete Type keeps its own Type identity while satisfying that contract. A Capsule is one Type role that can own state and Methods, while a Variable Type is another Type role that can inherit a parent contract. These declarations do not create runtime instances. Runtime instance creation and reference identity belong to their runtime and Memory/Reference contracts. `Error`, `Duration`, `Signed`, and `Boolean` may name Abstraction contracts, while `I32`, `Second`, and `Bool` may be Capsule Types that satisfy them. Whether a particular pair conforms is determined by its declared and inherited callable Methods, not by the names or by treating one declaration as an instance of the other.

Which of the two a signature names follows from who owns the signature:
1. A signature owned by an abstraction names the concept — `Signed` for a signed integer of any width, `Duration` for a span in any unit, `Boolean` for a truth value — because it may name abstractions only ([What You Cannot Do](#what-you-cannot-do)).
2. A signature owned by a concrete Type may name concrete Types, including its own Type, subject to the method and abstraction signature contracts.

What a contract names is the concept; the unit or width it is measured in is the implementation's to choose, finer-grained, and never a floor the contract must meet. An implementation is free to be more precise than what it is asked for, and asking for less is what keeps it so: a contract that fixed a unit or a width would make every implementation of it exactly that resolution, for no gain in meaning. What the contract keeps is the magnitude asked for — the span, the count — and it loses only the measure that magnitude is expressed in.

### Sharing Behavior Across Implementations
If multiple capsules need to share common behavior (e.g., a default "presence check" implementation reused by multiple types implementing the same abstraction), Khayyam requires **explicit delegation** rather than default implementations. You define the shared behavior in an ordinary capsule, and each implementing capsule explicitly delegates to it:

```khayyam
tp PresenceHelper cp {}
tp CheckPresence mt (self PresenceHelper) () (result Bool, err Error) {}

tp CheckPresence mt (self RedisStore) () (result Bool, err Error) {
   self.helper.CheckPresence()(result, err)
}
```

This is deliberate, visible boilerplate. It keeps the execution path explicit and linear, with no implicit routing.

### Dispatch Strategy
The grammar states no strategy for resolving a call through an abstraction and offers no syntax to choose one; what a Khayyam compiler does at a given call site is [Compiler](../../compiler/compiler.md)'s business.

### Abstraction Realization (Implicit Satisfaction)
Khayyam introduces no explicit syntax or keyword (such as `impl` or `implements`) to bind a Type to an Abstraction (`ab`). Satisfaction is structural: the Type's declared and inherited Methods are checked against the contract.

- **Rule**: A Type satisfies an `ab` when its declared or inherited callable Methods meet every required signature. Inheriting an Abstraction's required Method signatures establishes a contract surface but does not itself implement those Methods. A runtime reference whose Variable Type names the Abstraction as its parent may refer only to a referent Type that satisfies that Abstraction. Influencing-variable Types must match exactly; influenced-variable Types must match exactly unless a separately specified and checked result contract justifies narrowing (see [Covariant Return Types in Polymorphism](../polymorphism/polymorphism.md#covariant-return-types)). An implementation Method may name its concrete Type as receiver while the required Method names the Abstraction receiver; lookup applies the conformance relation.
- **Where it is judged**: wherever a contract requires an Abstraction, including the referent contract of a Variable Type parented by that Abstraction and a method position typed by it. A Type with a missing required Method or a mismatched signature does not satisfy the Abstraction.

This design resembles structural interface satisfaction: a Type may satisfy an Abstraction when its available callable Methods match the required signatures, without an explicit implementation declaration. It therefore permits accidental satisfaction, where an unrelated Type happens to expose a matching method set. Deliberate satisfaction is a separate intent concern addressed through composition and delegation; it does not alter the structural check. See *Deliberate Satisfaction Is Composed, Not Declared*, below.

### Deliberate Satisfaction Is Composed, Not Declared
The language does not provide a separate `implements` marker or sealed conformance declaration. A Variable Type may explicitly name an Abstraction as its parent with `tp Name vr { Abstraction }`; this is a Type-inheritance declaration, not a second identity or an implementation-intent flag. Other Types may satisfy Abstractions structurally through their declared and inherited Methods. [Type_Implementation_Intent](../../type-implements/implements.md) expresses intent at the protocol level through the `DeclaredAbstractions` contract; this metadata does not replace structural conformance.

A Type that records deliberate satisfaction uses the `DeclaredAbstractions` intent contract and explicitly delegates the methods each claimed Abstraction requires, naming the Type that owns the behavior. [*Rejection of Default Implementations*](#rejection-of-default-implementations) still requires each behavior to be explicit, and [Type → Explicit Behavior Ownership](../../type/type.md#explicit-behavior-ownership) requires every method of a component to be defined in its own source or delegated by it. The intent contract is described by the [Type_Implementation_Intent protocol](../../type-implements/implements.md).

The intent Abstraction is then satisfied by the ordinary structural check — wherever the contract is required, the same signature comparison decides, and a missing or unmatched Method is the same failure it is for any other Abstraction. Declaring the intent grants no exemption from satisfaction and no guarantee beyond it; what it adds is the undertaking itself, written beside the delegations that discharge it, where tooling and readers find it.

For the same reason no verification mechanism of its own is called for. The delegations are ordinary source and the intent abstraction is judged by the ordinary rule, so a deliberate declaration is judged the way any other satisfier is.

### Rejection of Default Implementations
Khayyam explicitly **rejects** default method implementations (also known as "default trait methods" in Rust or "default interface methods" in Java 8+). An abstraction (`ab`) is a pure behavioral declaration with no executable logic of its own.

**Rationale:** Allowing executable logic inside an abstraction violates its purity as a declaration of required behavior in two ways:

1. **It breaks the "what, not how" invariant.** An abstraction should describe *what* behavior is required, never silently supply *how* that behavior is implemented. When an abstraction contains a method body, it becomes a partial implementation — a hybrid that is neither a clean specification nor a clean type, making the execution path harder to reason about.
2. **It introduces implicit, dynamic routing behavior.** Default methods create a form of implicit inheritance: the method body lives in the abstraction, but executes in the context of the concrete capsule. This reintroduces the same class-hierarchy confusion that composition-over-inheritance patterns were designed to avoid.

**The alternative — explicit delegation:** Shared behavior across multiple capsules lives in an ordinary capsule, and each implementer explicitly delegates to it. This is one line of boilerplate per implementation site, but it keeps the execution model completely transparent:

```khayyam
tp DefaultValidator cp {}
tp Validate mt (self DefaultValidator) () (result Bool, err Error) {}

tp Validate mt (self UserRecord) () (result Bool, err Error) {
   self.validator.Validate()(result, err)
}
```

### Abstraction Validation and DX Scaffolding
The grammar has no implementation keyword, so which Types satisfy a given Abstraction is not written at any one place in source; finding them, and generating or verifying delegation, is tooling's work, not the language's.

### Behavior Over Type Identity
The general rule for choosing an abstraction's contract types and keeping realization-specific Types with their implementation belongs to [Type](../../type/type.md#categories-of-type). Khayyam's syntax for expressing a same-type relation is specified in [Polymorphism: Generic Syntax vs Generic Capability](../polymorphism/polymorphism.md#generic-syntax-vs-generic-capability).

#### A Note on Parametric Polymorphism
The cross-language choice of which type relation belongs in an Abstraction is governed by [Type](../../type/type.md#categories-of-type). Khayyam's supported parameterized forms and their theoretical limits are owned by [Polymorphism in Khayyam](../polymorphism/polymorphism.md).
