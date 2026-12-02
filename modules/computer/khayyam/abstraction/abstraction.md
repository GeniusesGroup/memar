# Abstraction in Khayyam

## Abstract

This document describes how Khayyam writes Abstraction Types, their required Methods, composition, and satisfaction. The shared meaning of the Abstraction Type role belongs to [Type Abstraction](../../type-abstraction/type-abstraction.md); this document owns the Khayyam source forms and the restrictions chosen for this language.

## Introduction

### Motivation

Khayyam's Abstraction design addresses three separate questions: how a contract states required behavior, how a Type is recognized as satisfying it, and where shared executable behavior belongs. Khayyam chooses declarations without method bodies, structural satisfaction, and explicit delegation for shared behavior. Those choices keep the source form small while making the behavior-providing Type visible.

Other languages make different choices. Structural satisfaction can allow an unrelated Type to match a contract accidentally; explicit implementation declarations can make intent visible but add declarations; default methods can combine a requirement with executable behavior. Khayyam's language choices are described below. The general distinction between a behavioral contract and the Type that fulfills it is described in [Type Abstraction](../../type-abstraction/type-abstraction.md).

#### The Problem This Document Solves

This language design needs an Abstraction form that composes behavioral requirements and can be used as a contract without embedding implementation bodies. The syntax also needs to make clear where a Type's own behavior is declared and how satisfaction is determined.

#### Concrete Pain Points Addressed

- Structural satisfaction is concise, but a Type may satisfy a contract without its author explicitly naming that intent. Khayyam keeps the structural check; deliberate intent is represented separately and does not change the check.
- An explicit `impl`-style form could record a conformance claim, but would introduce another source declaration. Khayyam does not use that form.
- Parameterized contracts need to preserve the selected Type relation across their signatures. Khayyam's supported parameterized form and its limits are documented in [Polymorphism in Khayyam](../polymorphism/polymorphism.md).
- A default Method body would put executable behavior in the contract declaration. Khayyam keeps required behavior and behavior-providing Methods separate.

## Explanation

### What Is an Abstraction in Khayyam?

An Abstraction is a Type role for a named behavioral contract. It names required behavior; it does not create parties, reciprocal obligations, or commitments in the sense of a contract ([Protocol vs Contract](../../../knowledge/protocol/protocol.md#protocol-vs-contract)). The Type model, rather than this language document, defines the shared meaning of the role. In Khayyam, `tp Reader ab` declares an Abstraction named `Reader`; the required Methods are declared separately with `Reader` as their owner:

```khayyam
tp Reader ab

tp Read mt (self Reader) () (data Element, err Error)
tp Close mt (self Reader) () (err Error)
```

The Khayyam declaration does not itself create a runtime instance. Whether another Type may be used where `Reader` is required is a conformance question, described below.

### Defining an Abstraction

An Abstraction is declared with the `ab` role. Its required Method declarations are separate Type declarations, attached to the Abstraction as owner:

```khayyam
tp Reader ab

tp Read mt (self Reader) () (data Element, err Error)
tp Close mt (self Reader) () (err Error)

tp Element ab
tp Error ab
```

In this example, `Element` and `Error` are Abstraction Types. Khayyam restricts the types named in an Abstraction-owned Method signature to Abstractions; a concrete Type there is not part of the language's contract form.

An Abstraction may compose other Abstractions by listing them inside its block. The composed declarations add requirements; they do not provide behavior. For example, the Error module's `Error` Abstraction composes the error contracts it requires in [`error.kh`](../../../process/error/protocol/error.kh); the source declaration is the authority for which contracts it names.

### Satisfying an Abstraction

Under Khayyam's structural model, a Type satisfies an Abstraction when its available callable Methods meet the required signatures. The language has no `implements` keyword. A requirement may be met by a Method declared for the Type or by an inherited Method where the applicable Type relation permits it.

```khayyam
tp FileHandle cp {}

tp FileReader_Handle vr { FileHandle }
tp FileReader cp {
    FileReader_Handle
}

tp Read mt (self FileReader) () (data Element, err Error) {}
tp Close mt (self FileReader) () (err Error) {}

tp Archive cp {}
tp archive vr { Archive }
tp myFileReader vr { FileReader }
tp failure vr { Error }

tp Drain mt (self Archive) (source Reader) (err Error)
archive.Drain(myFileReader)(failure)
```

Here the call position names the `Reader` contract, while `myFileReader` is intended to name a value whose declared Type satisfies that contract. The example distinguishes the contract named by the signature from a concrete realization; it does not define runtime reference construction. The check also applies where a Variable Type declares an Abstraction parent. The Variable Type and conformance relations are explained in [Type Variable](../../type-variable/type-variable.md).

### What You Cannot Do

- An Abstraction-owned Method declaration has no executable body. It states a required signature.
- An Abstraction-owned Method signature names Abstraction Types, not concrete Types. This is a Khayyam signature restriction, not the general definition of an Abstraction role.
- Khayyam has no explicit `impl` or `implements` declaration form.
- An Abstraction does not supply a default implementation. Shared executable behavior is declared on an ordinary behavior-providing Type and called or delegated to explicitly.

### An Abstraction Contract and a Concrete Type

An Abstraction and a concrete Type keep distinct Type identities. A Capsule is one Type role that may own state and Methods; a Variable Type is another role that may inherit a parent Type contract. Neither declaration is itself a runtime instance. Runtime instance creation and reference identity belong to their runtime and memory contracts.

Names such as `Error`, `Duration`, `Signed`, and `Boolean` can express behavioral concepts in an Abstraction contract; names such as `I32`, `Second`, and `Bool` can express concrete realizations. Whether a particular Type satisfies a particular Abstraction depends on the declared Type and Method relations, not on their names.

Khayyam's signature restriction means an Abstraction-owned signature names Abstraction contracts. A Method owned by a concrete Type may name concrete Types, including its own Type, subject to the applicable signature contract. The contract can leave unit or width choices open—for example, a duration contract need not choose seconds or nanoseconds—but the declarations and conformance relation decide which concrete Types are accepted.

### Sharing Behavior Across Implementations

When multiple Types need the same executable behavior, Khayyam places that behavior on a behavior-providing Type and makes each consumer call or delegate to it explicitly:

```khayyam
tp PresenceHelper cp {}
tp CheckPresence mt (self PresenceHelper) () (result Bool, err Error) {}

tp CheckPresence mt (self RedisStore) () (result Bool, err Error) {
   self.helper.CheckPresence()(result, err)
}
```

The Abstraction declares a requirement; the helper owns reusable behavior; the consuming Type makes the delegation visible. The contract does not silently route calls to the helper.

### Dispatch Strategy

The source form does not select a dispatch strategy for a call through an Abstraction. Resolution and execution at a call site belong to the compiler and target contracts.

### Abstraction Realization (Implicit Satisfaction)

Khayyam introduces no explicit syntax or keyword to bind a Type to an Abstraction. Satisfaction is structural: the Type's available declared and inherited Methods are checked against the required signatures.

A Variable Type that names an Abstraction as its parent declares a contract for the referent; a referent Type must satisfy that Abstraction. This document does not define reference identity, aliasing, or storage. Method conformance compares the declared signatures: influencing Types match exactly, and influenced Types follow the result compatibility contract, including the documented covariance case ([Covariant Return Types in Polymorphism](../polymorphism/polymorphism.md#covariant-return-types)). Inheriting an Abstraction's required Method declarations supplies a contract surface, not executable implementations. An implementation Method may name its concrete owner while the required Method names the Abstraction; lookup uses the conformance relation.

Structural satisfaction permits a Type to meet a contract even when its author did not record a deliberate intent to do so. That consequence follows from the language's chosen satisfaction model.

### Deliberate Satisfaction Is Composed, Not Declared

Khayyam provides no separate `implements` marker or sealed conformance declaration. A Variable Type may name an Abstraction as its parent, for example `tp Name vr { Abstraction }`; this declares the Type relation and does not create a second Type identity or an intent marker. Other Types may satisfy an Abstraction structurally through their available Methods.

A Type may also compose an intent contract such as `Type_Implementation_Intent` through the `DeclaredAbstractions` protocol. The intent records a deliberate claim; the same structural satisfaction check still applies. It does not make an unsatisfied Type conform, replace required Methods, or change method lookup.

### Rejection of Default Implementations

An Abstraction-owned Method has no executable body in Khayyam. Shared behavior therefore belongs to a behavior-providing Type, and a Type that uses it declares a call or delegation:

```khayyam
tp DefaultValidator cp {}
tp Validate mt (self DefaultValidator) () (result Bool, err Error) {}

tp Validate mt (self UserRecord) () (result Bool, err Error) {
   self.validator.Validate()(result, err)
}
```

This keeps the contract declaration separate from the Type that owns the executable behavior. It also makes the call path visible in source instead of supplying an implicit default route.

### Abstraction Validation and DX Scaffolding

The language's structural model does not require one source declaration listing every Type that satisfies an Abstraction. Finding conforming Types, reporting incomplete method sets, and suggesting explicit delegation are toolchain or project-tooling responsibilities; they are not extra language syntax.

### Behavior Over Type Identity

An Abstraction contract may name a behavioral concept while leaving realization-specific Types to the Types that implement it. The general Type model discusses this distinction in [Categories of Type](../../type/type.md#categories-of-type). Khayyam's syntax for preserving a same-Type relation is described in [Polymorphism: Generic Syntax vs Generic Capability](../polymorphism/polymorphism.md#generic-syntax-vs-generic-capability).

#### A Note on Parametric Polymorphism

Khayyam's parameterized Abstraction forms and their language limits are described in [Polymorphism in Khayyam](../polymorphism/polymorphism.md).
