---
Title: "Polymorphism in Khayyam"
Start Date: 2026-07-11
ID: 495494
---
# Polymorphism in Khayyam

## Abstract
Khayyam provides inclusion polymorphism through Abstraction conformance. This document states the language's polymorphism constructs and limits; the cross-language modeling rationale belongs to [Type: Generics and Ownership Ambiguity](../../type/type.md#generics-and-ownership-ambiguity). The parameterized form and its same-type relation are specified in [Parameterized Abstractions](#parameterized-abstractions) and [Generic Syntax vs Generic Capability](#generic-syntax-vs-generic-capability).

The Khayyam-specific domain-collection example is in [Generic Syntax Elimination](#generic-syntax-elimination-domain-specific-containers-and-the-anemic-domain-model). The compiler consuming the grammar determines how a call through an abstraction is performed.
## Introduction

### Assumptions and constraints
This document assumes familiarity with [Explicit Behavior Ownership](../../type/type.md#explicit-behavior-ownership). In Khayyam, a parameterized abstraction carries the selected Type through each position that names its parameter; the contract-level reason to state that relation is governed by [Type roles and relations](../../type/type.md#categories-of-type).

### Motivation

### The Problem This document Solves
Polymorphism is one of the most overloaded and confusing terms in programming language discourse. To many developers, "polymorphism" is synonymous with inheritance. Others equate it with generics. Still others think of it as function overloading. This confusion has real consequences: language designers add features they don't need (or omit features they do need) because they haven't clearly classified which form of polymorphism they're targeting.

Khayyam needs an explicit, documented classification of its polymorphism model for several reasons:

- **Unambiguous scope.** Without a classification, "polymorphism" in a Khayyam discussion can mean inclusion, parameters, or overloading at different times, and two correct-looking proposals can be argued against each other.
- **Developer education.** Developers coming from Java, Rust, Go, or C++ will have different assumptions about what "polymorphism" means. An explicit classification prevents misunderstandings and sets correct expectations.
- **Consistency with document 495493.** The Abstraction Design document defines the `ab` mechanism in detail but does not explicitly classify which polymorphism forms it provides. This document closes that gap. The dependency runs one way: Polymorphism *uses* Abstraction — an abstraction can exist with no polymorphic use whatsoever — and this document completes or specializes nothing about it.

### The Anemic Domain Model Problem with Generic Collections
The cross-language argument about generic storage and domain-owned behavior belongs to [Type: Generics and Ownership Ambiguity](../../type/type.md#generics-and-ownership-ambiguity). Khayyam's language-specific collection syntax and example are stated in [Generic Syntax Elimination](#generic-syntax-elimination-domain-specific-containers-and-the-anemic-domain-model).
### Concrete Pain Points Addressed
- **Java/C# developers** expect generics (`<T>`) for writing reusable algorithms. They need to understand that Khayyam's abstractions achieve the same code-reuse goal without the syntax, and when they might feel the absence.
- **Rust developers** expect trait bounds and explicit `impl` blocks for polymorphism. They need to understand how Khayyam's implicit structural satisfaction replaces that ceremony, and what the tradeoffs are.
- **Go developers** expect interface-based polymorphism plus (since Go 1.18) limited generics. They need to understand why Khayyam chose not to follow Go's path of adding generics on top of interfaces.
- **C++ developers** expect both templates (compile-time polymorphism) and virtual functions (runtime polymorphism). They need to understand that Khayyam reaches polymorphism one way — through abstractions — and does not distinguish the two.

## Explanation

### What Is Polymorphism?
Polymorphism lets code operate on references to different Types through a stated contract. Khayyam's Abstraction conformance supports that reuse by admitting conforming Types at Abstraction-typed positions, while Abstraction extension relates broader and narrower behavioral requirements. These mechanisms do not by themselves establish every type relation expressible in a parametric type system. The limited parameterized-abstraction form does not establish equivalence to a full parametric type system; the required behavior and relations must be checked for each proposed use.

### The Two Polymorphism Mechanisms
1. **Writing code that accepts any Abstraction-conforming Type (inclusion through conformance)**
This is the primary form of polymorphism in Khayyam. A method may accept an Abstraction as a parameter Type. Any Type that satisfies that Abstraction can be reached through the corresponding reference:
```khayyam
tp Hasher ab
tp Bytes ab
tp Digest ab
tp Error ab

tp Process mt (self Service) (h Hasher, data Bytes) (d Digest, err Error) {
    h.Hash(data)(d, err)
}
```
Whether `Process` receives a `Sha256Hasher`, a `Md5Hasher`, or a `SaltyHasher` (which extends `Hasher`), the code works. One declaration of `Hash` covers every Type that satisfies `Hasher`.

2. **Composing abstractions to create richer abstractions (Abstraction Extension)**
You can build more specific Abstractions by including other Abstractions. This extends the contract: a Type conforming to the more specific Abstraction can be used where the included, broader Abstraction is required, when the conformance and signature rules are met:
```khayyam
tp Hasher ab
tp Bytes ab
tp Digest ab
tp Error ab

tp Hash mt (self Hasher) (data Bytes) (d Digest, err Error)

tp SaltyHasher ab {
    Hasher
}

tp Salt mt (self SaltyHasher) () (s Bytes)
```
A `SaltyHasher` can be passed to any function expecting a `Hasher`, because it includes `Hasher`'s requirements. This is inheritance in its correct sense: requirements flow, behavior does not. The implementing capsule owns every method it defines.

### Polymorphism Without Generics: Domain-Specific Containers
The cross-language rationale belongs to [Type: Generics and Ownership Ambiguity](../../type/type.md#generics-and-ownership-ambiguity). The Khayyam-specific public surface and its type-safety boundary are shown in [Generic Syntax Elimination](#generic-syntax-elimination-domain-specific-containers-and-the-anemic-domain-model) and its [Domain-Specific Containers](#domain-specific-containers) example.
### What the Grammar Does Not Admit
- No generic methods: a reusable operation whose type relation is behavioral is written as an ordinary method taking the abstraction it requires. Where the same selected type must occupy multiple positions, a parameterized abstraction may state that relation — `tp Process mt (self Service) (h Hasher, data Bytes) (d Digest, err Error)`.
- No method overloading: each method name has exactly one signature.
- No implicit type coercion: an `Int32` does not silently become an `Int64`, or any other type. A change of type is an explicit method call.
- No generic collection types: there is no `List<T>`, `Map<K, V>`, or `Set<T>` to name. [Domain-Specific Containers](#domain-specific-containers) below states what a collection of domain values is instead.

### Parameterized Abstractions
A type parameter belongs to an abstraction declaration and is available in that abstraction's composition and method signatures:

```khayyam
 tp Assignment[T] ab
 tp Set mt (self Assignment[T]) (new T) (err Error)
```

A use such as `Assignment[File_Name]` binds `T` to the declared `File_Name` type. The parameter preserves the same selected type wherever `T` appears. A parameterized abstraction can compose another parameterized abstraction with the same binding, as `Assignment_DefaultValue[T]` composes `Assignment[T]` and `DefaultValue[T]`.

Type parameters have no separate constraints in this form; each argument must name a visible Type. The type parameter is a compile-time relation in the behavioral contract. It does not create a runtime Type, a Type_Identifier, or a Type instance, and does not construct a value. `Types.GetByID` continues to look up a registered Type; a value factory and a Codec remain separate concerns.

Only abstractions may declare type parameters. Capsules, methods, and collection types do not have parameter lists. Generic arguments are checked for declared arity by the current Khayyam gate. The gate does not establish method argument/result compatibility or execution; the consuming type checker must enforce the instantiated signatures.

### Generic Syntax vs Generic Capability
In Khayyam, one parameter T used in multiple positions requires those positions to name the same selected Type. An abstraction-typed position admits any conforming Type and does not establish that two values have the same concrete Type. The contract-level decision to state a type relation belongs to [Type → Categories of Type](../../type/type.md#categories-of-type).

### A Note on Ad-Hoc Behavior via Type Inspection
A rare but real need is to execute completely different logic based on the concrete type behind an abstraction — not merely to reach that type's own implementation, but to branch on which type it is. The grammar admits no construct that does this: no statement tests what a value's concrete type is, and an abstraction-typed position names the abstraction. Where behavior differs per concrete capsule, each capsule provides its own implementation of the abstraction's methods, and the call reaches the one belonging to the capsule it was made on.

This need arises primarily in the context of ADTs, where the abstraction principle itself is intentionally suspended (ADTs exist precisely to enable type-based branching).

### Polymorphism Classification in Khayyam
The foundational classification of polymorphism types in programming language theory comes from Christopher Strachey's 1967 lecture, later refined by Luca Cardelli and Peter Wegner (1985). They identify two major categories:

| Category | Strachey's term | Description |
|----------|----------------|-------------|
| **Ad-hoc** | Ad-hoc polymorphism | The same operation behaves differently for different types. Each type may have a completely different implementation. |
| **Universal** | Parametric polymorphism | A single implementation works uniformly across all types. The code is written once and instantiated for each concrete type. |
| **Universal** | Inclusion polymorphism (often called subtype polymorphism in the literature) | A value can be used at a position whose contract accepts its declared relation to a broader behavioral requirement. The name of the taxonomy does not by itself settle whether the relation is inheritance, conformance, or identity. |

Cardelli and Wegner further divide ad-hoc polymorphism into **overloading** (same name, different implementations based on argument types) and **coercion** (implicit type conversion). This gives us the full taxonomy:

```
Polymorphism
├── Ad-hoc
│   ├── Overloading (e.g., C++ function overloading)
│   └── Coercion (e.g., implicit int → float)
└── Universal
    ├── Parametric (e.g., Java generics, Rust generics, Haskell type variables)
    └── Inclusion / Subtype (e.g., Java interfaces, Go interfaces, Rust trait objects)
```

Additionally, the academic literature recognizes **row polymorphism** (structural polymorphism on records/structs, found in ML-like languages) as a distinct form that enables extensible record types.

### Khayyam's Position in This Taxonomy
**Supported:**

| Form | Mechanism in Khayyam | Notes |
|------|---------------------|-------|
| **Inclusion / substitutability through conformance** | Abstraction conformance (`ab`) | A Type satisfying an Abstraction can be used at a position requiring that contract. The Type keeps its own identity. |
| **Parametric type relations** | Type parameters on abstractions | One parameter can relate multiple signature positions to the same selected type. |
| **Behavioral reuse through abstractions** | Abstraction-typed method positions | A method operates through the declared behavior for each conforming instance; see [Generic Syntax vs Generic Capability](#generic-syntax-vs-generic-capability) for the type relation this does not establish. |
| **Ad-hoc polymorphism via constrained interfaces** | Abstraction Types as method parameters | When a method accepts an Abstraction Type, it can operate through each conforming Type's method implementation. The same operation (`h.Hash(data)(d, err)`) can dispatch to behavior owned by the concrete Type. |

**Other syntax not admitted:**

| Rejected Syntax | Why rejected |
|----------------|-------------|
| **Generic capsules and methods** | Type parameters are available on abstractions only; capsules and method declarations have no type-parameter list. Abstraction conformance provides behavioral reuse; whether a particular requirement also needs a relation among concrete argument or result types must be established from that requirement, rather than assumed away by the syntax decision. |
| **Function/method overloading** | Overloading introduces ambiguity: the same name maps to multiple implementations based on argument types. This conflicts with Khayyam's goal of explicit, unambiguous code. Each method has exactly one signature. If different behavior is needed for different types, abstraction conformance provides it cleanly. |
| **Implicit type coercion** | Implicit type conversions create hidden behavior that is difficult to reason about and can introduce subtle bugs. Khayyam's philosophy of total explicitness rejects all implicit conversions. If a type change is needed, it must be done explicitly via a method call. |
| **Row polymorphism** | While theoretically interesting, row polymorphism is primarily useful for extensible record types. Khayyam's capsules are strictly encapsulated (internal fields are never exposed), so the structural extensibility that row polymorphism provides is not applicable. |

### How Inclusion Polymorphism Works in Detail

#### Substitutability Through Abstraction Conformance
When a Type satisfies an Abstraction, a reference to it may be used where that Abstraction is required. This is substitutability by conformance: the position depends on the declared behavior contract, while the satisfying Type retains its own identity. It is separate from explicit Type inheritance, which names a parent Type and inherits its declared structure and callable Methods.

```khayyam
tp FileHandle cp {
}
tp FileReader_Handle vr { FileHandle }
tp FileReader cp {
    FileReader_Handle
}
tp Read mt (self FileReader) () (data Element, err Error) {}
tp Close mt (self FileReader) () (err Error) {}

tp TcpConn cp {
}
tp NetworkReader_Connection vr { TcpConn }
tp NetworkReader cp {
    NetworkReader_Connection
}
tp Read mt (self NetworkReader) () (data Element, err Error) {}
tp Close mt (self NetworkReader) () (err Error) {}

tp CopyAll mt (self Service) (src Reader, dst Writer) (err Error) {
}
```

#### Substitutability Through Abstraction Extension
When Abstraction `B` composes Abstraction `A`, `B` adds requirements to `A`'s contract. A Type satisfying `B` may be used where `A` is required when the conformance and signature-compatibility rules are met:

```khayyam
tp Serializer ab {}
tp Serialize mt (self Serializer) (data Bytes) (out Bytes, err Error)

tp VersionedSerializer ab {
    Serializer
}
tp VersionInfo ab

tp Version mt (self VersionedSerializer) () (v VersionInfo)
```

A Type satisfying `VersionedSerializer` may be used where `Serializer` is required because its contract includes `Serializer`'s requirements. This is substitutability through contract inclusion; it does not make either Abstraction or the satisfying Type identical to the other. No behavior is transferred, only requirements.

#### Covariant Return Types
A narrower produced result can satisfy a wider abstraction only when the call contract preserves type safety for the entire call. The influenced group does not by itself declare a fresh, write-only result. Position representation and whether a pre-existing value may be observed or changed belong to the call and runtime contracts; Khayyam does not establish a universal by-reference convention. Consequently, substituting a method with a `Car` position for one with a `Product` position is not justified solely because `Car` satisfies `Product`. A caller may already hold a different `Product` implementer; the implementation must not observe it as a `Car` before producing a result. A library and its toolchain must establish the relevant initialization, read and delivery contract before such a substitution is accepted. This document establishes no universal result-slot mechanism. Until that contract is specified, narrowed influenced-variable signatures are not demonstrated by abstraction conformance alone.

#### What the Grammar Says About Dispatch
The grammar states nothing about how a call through an abstraction is performed, and offers no syntax to choose: the same polymorphic code may be performed differently at different call sites depending on what is knowable where, and no declaration expresses a preference. That decision, and what it costs at each call site, belongs to the compiler that consumes this grammar — see [Compiler](../../compiler/compiler.md).

### Relationship to Parametric Polymorphism
The relationship between structural subtyping and parametric polymorphism depends on the type systems and translations being compared. [Structural Subtyping as Parametric Polymorphism (Tang et al., 2023, OOPSLA)](https://doi.org/10.1145/3622836) studies how row and presence polymorphism can encode structural subtyping for records and variants. Its results apply to Khayyam only if Khayyam's type and operational rules correspond to the systems studied.

Several familiar generic forms reflect constraints in particular languages rather than universal requirements. Single-return methods, nullability and exception models motivate forms such as Option and Result. Khayyam's influenced-variable groups and Error abstraction change those constraints, so those familiar forms do not themselves establish a need for a parameterized contract.

An abstraction-typed parameter admits each conforming instance through its declared behavior; this alone does not establish equivalence to a parametric system. No correspondence between Khayyam's type and operational rules and the studied systems is established here. The bounded same-type relation Khayyam does support is specified in [Generic Syntax vs Generic Capability](#generic-syntax-vs-generic-capability).
### Generic Syntax Elimination: Domain-Specific Containers and the Anemic Domain Model
This section states Khayyam's language-specific collection syntax; the cross-language modeling rationale is owned by [Type: Generics and Ownership Ambiguity](../../type/type.md#generics-and-ownership-ambiguity).

#### Domain-Specific Containers
The cross-language reason to model a behavior-owning Type rather than expose generic storage belongs to [Type: Generics and Ownership Ambiguity](../../type/type.md#generics-and-ownership-ambiguity). This Khayyam example shows the language-specific public surface; the retrieval behavior of its raw storage remains a separate contract to verify.
```khayyam
tp ConnectionEntries ab
tp Add mt (self ConnectionEntries) (id ConnectionID, con Connection) (err Error)
tp Get mt (self ConnectionEntries) (id ConnectionID) (con Connection, err Error)
tp ConnectionList_Entries vr { ConnectionEntries }
tp ConnectionList cp {
    ConnectionList_Entries
}

tp AddConnection mt (self ConnectionList) (con Connection) (err Error) {
    tp conID vr { ConnectionID }
    con.ConnectionID()(conID, err)
    self.ConnectionList_Entries.Add(conID, con)(err)
}

tp GetConnection mt (self ConnectionList) (id ConnectionID) (con Connection, err Error) {
    self.ConnectionList_Entries.Get(id)(con, err)
}
```

The public signatures state a `Connection` boundary. They do not establish that the raw map preserves the relation between an inserted value and a later retrieval, or that an `Element` result may fill a `Connection` position. Field privacy can protect an insertion invariant, but that invariant needs an explicit, checked retrieval contract before the shown body is accepted. The same raw store may otherwise contain different `Element` implementers. An invalid public `Service` argument and an invalid internal narrowing are separate checks; rejecting the former does not prove the latter. No implicit downcast or generic mechanism is inferred here.

#### Closed vs. Open Type Parameters — Why "How Many Layers" Is the Wrong Test
When evaluating whether a generic-like parameter is safe to keep in a host language lacking Khayyam's abstraction model, the relevant question is not how many call layers separate the definition from its use, but whether the parameter is **closed** or **open** at its point of definition. A closed parameter is one the defining package itself binds to a fixed, framework-owned type (e.g. a container operation defined in terms of `Element`, where `Element` is always resolved by the framework, never chosen anew by each caller) — this carries no propagation cost, regardless of how many layers exist below or above it. An open parameter is one whose concrete binding is deferred to the caller (e.g. `Encoder[BUF any]`, where `BUF` must be supplied by whoever constructs an `Encoder`) — this is virulent by construction: every intermediate layer between the parameter's origin and its final concrete binding must either propagate the same open parameter or collapse it early via type erasure. Whether that path happens to be one layer or five is incidental; what matters is whether the parameter ever reaches call sites (e.g. business-logic service implementations) that must remain readable and free of type-system bookkeeping. A closed parameter keeps its binding at the definition, while an open parameter requires every intermediate layer to preserve or close that binding; this rule remains observable when a host language realizes the abstraction.

#### Dynamic Dispatch Reducibility
Whether dynamic dispatch is *always* reducible to a compile-time-resolved form was initially raised as an open dispute. For Memar it resolves in the affirmative from the base layer's own principles: dispatch among candidates may defer to runtime, but the candidate set and every candidate's implementation must already be spelled out in source — [Explicit Behavior Ownership](../../type/type.md#explicit-behavior-ownership) permits no behavior the source does not define — and a genuinely runtime-only type selection, whose target set or implementation arrives while the system runs, would mint structure in execution, which [Structure Is Fixed by Definition](../../type/type.md#structure-is-fixed-by-definition) excludes outright. Selection within the established closure is execution (the base principle's first boundary clause), not structural change.

#### No Method Overloading
A method name has exactly one signature. With inclusion polymorphism, behavior that differs per concrete capsule is expressed by each capsule implementing the abstraction's methods, so a second path to the same need would leave two mechanisms competing for the same declaration name.

#### Why the Matrix Question Does Not Challenge This document
The question most often raised against Khayyam's design takes a form like "what about `Matrix<T, const N: usize>`?" — but this question conflates two fundamentally different concerns. The `T` parameter is a polymorphism question (supported through abstraction conformance where the required behavior and type relations are expressible; full parametric equivalence is not established here). The `const N` parameter is a **type-level computation** question: it encodes a compile-time fact (the matrix dimension) into the type identity, which is then a fact about the type rather than a requirement the type states.

In current mainstream languages, type parameters have become a general-purpose communication channel between the developer and whatever consumes the type. When a language lacks other mechanisms for conveying compile-time facts (dimension constraints, memory layout hints, optimization metadata), the only available channel is the type system — so developers encode everything into type parameters. This is not a strength of generic syntax; it is a consequence of lacking alternatives.

**Khayyam's design position:** a compile-time fact is not identity information, and the grammar does not let a type carry it as one. Whether a fact beyond the five Type roles a signature may name belongs in the language at all, and if so through what construct, is an open question for the language — one this document does not settle.

This separates three concerns that generic syntax conflates:

- **Polymorphic reuse** — supported through abstraction conformance where the required behavior and type relations are expressible; full parametric equivalence is not established here.
- **Compile-time facts** (dimensions, layout constraints, optimization hints) — not identity. Whether they are stated through an abstraction a type composes, or left to a tool's rules, is unsettled; either way they are not written into type identity.
- **Rule verification** (dimension and unit compatibility, state machine transitions, protocol constraints) — a rule about an operation, not an identity property of a type. A matrix multiplication requiring compatible dimensions says nothing about what a `Matrix` is.

The remaining work is what the language states about compile-time facts, if anything; that belongs to whichever document owns the question rather than to this polymorphism-focused document.
