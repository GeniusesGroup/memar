---
Title: "Polymorphism in Khayyam"
Start Date: 2026-07-11
ID: 495494
---
# Polymorphism in Khayyam

## Abstract
Khayyam provides inclusion polymorphism through abstraction conformance: code written against an abstraction can use the behavior of each conforming capsule. This document explains that mechanism, abstraction extension, the parameterized abstractions it admits, other syntax it rejects, and the boundaries of reuse. Type parameters are supported on abstractions when signatures must preserve a shared type relation; generic capsules, generic methods, function overloading and implicit coercion are absent. Behavioral reuse through abstractions does not by itself establish full parametric expressiveness or same-type relations across multiple positions; [Relationship to Parametric Polymorphism](#relationship-to-parametric-polymorphism) states the limit of the theoretical comparison. The compiler consuming the grammar determines how a call through an abstraction is performed.

Domain-specific capsules express public behavioral boundaries for collections and algorithms. Their public signatures alone do not prove the type safety of retrieval from raw storage; [Domain-Specific Containers](#domain-specific-containers) identifies the separate contract that such an implementation requires.

## Introduction

### Assumptions and constraints
This document assumes familiarity with [Explicit Behavior Ownership](../../type/type.md#explicit-behavior-ownership). Type parameters state a relation among values, while each required behavior still has one visible owner. A parameterized abstraction therefore supplements behavior-based modeling only where its signatures need the same selected type in multiple positions.

### Motivation

### The Problem This document Solves
Polymorphism is one of the most overloaded and confusing terms in programming language discourse. To many developers, "polymorphism" is synonymous with inheritance. Others equate it with generics. Still others think of it as function overloading. This confusion has real consequences: language designers add features they don't need (or omit features they do need) because they haven't clearly classified which form of polymorphism they're targeting.

Khayyam needs an explicit, documented classification of its polymorphism model for several reasons:

- **Unambiguous scope.** Without a classification, "polymorphism" in a Khayyam discussion can mean inclusion, parameters, or overloading at different times, and two correct-looking proposals can be argued against each other.
- **Developer education.** Developers coming from Java, Rust, Go, or C++ will have different assumptions about what "polymorphism" means. An explicit classification prevents misunderstandings and sets correct expectations.
- **Consistency with document 495493.** The Abstraction Design document defines the `ab` mechanism in detail but does not explicitly classify which polymorphism forms it provides. This document closes that gap. The dependency runs one way: Polymorphism *uses* Abstraction — an abstraction can exist with no polymorphic use whatsoever — and this document completes or specializes nothing about it.

### The Anemic Domain Model Problem with Generic Collections
Generic collections create an illusion of correctness: domain logic that must live inside the container (e.g. "no duplicate Service IDs in this list") gets pushed outside the encapsulated type into disconnected layers (controllers, random services) because the generic abstraction has no room for it — directly breaking encapsulation and producing "Anemic Domain Models." Generic syntax (`<T>`) also introduces parsing/readability overhead that conflicts with Khayyam's minimal-syntax philosophy.

The problem is structural, not incidental. A `List<Connection>` cannot carry any domain-specific behavior — it is, by design, a type-agnostic container. But real domain logic needs type-specific containers: a `ConnectionList` that prevents duplicate connections, enforces connection lifecycle rules, and provides domain-meaningful query methods. By forcing all containers through the generic straitjacket, languages incentivize developers to push validation and business rules into external services rather than encapsulating them within the type itself.

### Concrete Pain Points Addressed
- **Java/C# developers** expect generics (`<T>`) for writing reusable algorithms. They need to understand that Khayyam's abstractions achieve the same code-reuse goal without the syntax, and when they might feel the absence.
- **Rust developers** expect trait bounds and explicit `impl` blocks for polymorphism. They need to understand how Khayyam's implicit structural satisfaction replaces that ceremony, and what the tradeoffs are.
- **Go developers** expect interface-based polymorphism plus (since Go 1.18) limited generics. They need to understand why Khayyam chose not to follow Go's path of adding generics on top of interfaces.
- **C++ developers** expect both templates (compile-time polymorphism) and virtual functions (runtime polymorphism). They need to understand that Khayyam reaches polymorphism one way — through abstractions — and does not distinguish the two.

## Explanation

### What Is Polymorphism?
Polymorphism lets code operate on values of different types through a stated interface. Khayyam's abstraction conformance supports that reuse by admitting conforming capsules at abstraction-typed positions, while abstraction extension relates broader and narrower behavioral requirements. These mechanisms do not by themselves establish every type relation expressible in a parametric type system. The limited parameterized-abstraction form does not establish equivalence to a full parametric type system; the required behavior and relations must be checked for each proposed use.

### The Two Polymorphism Mechanisms
1. **Writing code that accepts any abstraction-conforming capsule (Inclusion/Subtype Polymorphism)**
This is the primary form of polymorphism in Khayyam. You write a method that accepts an abstraction type as its parameter. Any capsule that satisfies that abstraction can be passed in:
```khayyam
tp Hasher ab
tp Bytes ab
tp Digest ab
tp Error ab

// A method that works with ANY hasher — this is polymorphism
tp Process mt (self Service) (h Hasher, data Bytes) (d Digest, err Error) {
    h.Hash(data)(d, err)
}
```
Whether `Process` receives a `Sha256Hasher`, a `Md5Hasher`, or a `SaltyHasher` (which extends `Hasher`), the code works. One declaration of `Hash` covers every capsule that satisfies `Hasher`.

2. **Composing abstractions to create richer abstractions (Abstraction Extension)**
You can build more specific abstractions by including other abstractions. This creates a subtyping relationship where a capsule conforming to the more specific abstraction is automatically usable wherever the more general one is expected:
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
The question "what replaces `List<T>`?" reveals a modeling assumption that deserves examination. `List<T>` presents itself as a container — a storage structure parameterized by element type. But from the domain's perspective, what actually exists is not "a list of connections" but a **concept** — "the set of connections managed by this service" — that happens to use a list as its internal storage mechanism. The concept has its own identity, its own invariants (no duplicate connections, lifecycle rules), and its own behavior (query methods, bulk operations). None of these belong to a generic list; they belong to the concept itself.

A developer (or a code generator/AI assistant) therefore defines a domain-specific capsule, `ConnectionList`, whose public methods strictly accept and return only `Connection` capsules, and whose internal validation rules live directly inside its own methods — exactly where that logic belongs. Where a method needs to accept any implementer of a shared behavior, it refers to the abstraction directly (e.g. `Index(el Element)` rather than `Index[T](el T)`).

This is not a workaround for the absence of generics — it is the principled approach. The domain-specific capsule does more than a generic container ever could: it enforces domain invariants, provides domain-meaningful method names, and keeps all logic related to a collection of connections inside the type that represents that concept. The raw list or map is an implementation detail inside the capsule, not the public abstraction that application code interacts with.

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
Parameterized abstractions express a same-type relation where one is needed. Abstraction conformance remains the mechanism for behavioral reuse across different concrete types. Accepting two values through one behavior abstraction does not establish that they have the same concrete type; using one parameter `T` in multiple positions does. This bounded form does not by itself establish the full expressiveness of a general parametric type system, and it does not make generic containers a domain model.

### A Note on Ad-Hoc Behavior via Type Inspection
A rare but real need is to execute completely different logic based on the concrete type behind an abstraction — not merely to reach that type's own implementation, but to branch on which type it is. The grammar admits no construct that does this: no statement tests what a value's concrete type is, and an abstraction-typed position names the abstraction. Where behavior differs per concrete capsule, each capsule provides its own implementation of the abstraction's methods, and the call reaches the one belonging to the capsule it was made on.

This need arises primarily in the context of ADTs, where the abstraction principle itself is intentionally suspended (ADTs exist precisely to enable type-based branching).

### Polymorphism Classification in Khayyam
The foundational classification of polymorphism types in programming language theory comes from Christopher Strachey's 1967 lecture, later refined by Luca Cardelli and Peter Wegner (1985). They identify two major categories:

| Category | Strachey's term | Description |
|----------|----------------|-------------|
| **Ad-hoc** | Ad-hoc polymorphism | The same operation behaves differently for different types. Each type may have a completely different implementation. |
| **Universal** | Parametric polymorphism | A single implementation works uniformly across all types. The code is written once and instantiated for each concrete type. |
| **Universal** | Inclusion (subtype) polymorphism | A subtype can be used wherever its supertype is expected, based on a subtyping relationship. |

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
| **Inclusion (subtype) polymorphism** | Abstraction conformance (`ab`) | A capsule satisfying an abstraction is a subtype of that abstraction. This is Khayyam's primary polymorphism mechanism. |
| **Parametric type relations** | Type parameters on abstractions | One parameter can relate multiple signature positions to the same selected type. |
| **Behavioral reuse through abstractions** | Abstraction-typed method positions | A method can operate on any conforming instance through the declared behavior. This does not by itself establish the same-type relations or full expressiveness of parametric polymorphism. |
| **Ad-hoc polymorphism via constrained interfaces** | Abstraction types as method parameters | When a method accepts an abstraction type, it behaves differently for each concrete capsule that satisfies the abstraction. Each capsule provides its own implementation. This is a form of ad-hoc polymorphism — the same operation (`h.Hash(data)(d, err)`) dispatches to different code depending on the concrete type. |

**Other syntax not admitted:**

| Rejected Syntax | Why rejected |
|----------------|-------------|
| **Generic capsules and methods** | Type parameters are available on abstractions only; capsules and method declarations have no type-parameter list. Abstraction conformance provides behavioral reuse; whether a particular requirement also needs a relation among concrete argument or result types must be established from that requirement, rather than assumed away by the syntax decision. |
| **Function/method overloading** | Overloading introduces ambiguity: the same name maps to multiple implementations based on argument types. This conflicts with Khayyam's goal of explicit, unambiguous code. Each method has exactly one signature. If different behavior is needed for different types, abstraction conformance provides it cleanly. |
| **Implicit type coercion** | Implicit type conversions create hidden behavior that is difficult to reason about and can introduce subtle bugs. Khayyam's philosophy of total explicitness rejects all implicit conversions. If a type change is needed, it must be done explicitly via a method call. |
| **Row polymorphism** | While theoretically interesting, row polymorphism is primarily useful for extensible record types. Khayyam's capsules are strictly encapsulated (internal fields are never exposed), so the structural extensibility that row polymorphism provides is not applicable. |

### How Inclusion Polymorphism Works in Detail

#### Basic Subtyping Through Conformance
When a capsule satisfies an abstraction, it becomes a subtype of that abstraction in the type system. This is the Liskov Substitution Principle in action: any code written to work with the abstraction must also work correctly with any conforming capsule.

```khayyam
// Any capsule that defines Read and Close satisfies Reader
tp FileReader cp { handle FileHandle }
tp Read mt (self FileReader) () (data Element, err Error) { /* ... */ }
tp Close mt (self FileReader) () (err Error) { /* ... */ }

tp NetworkReader cp { conn TcpConn }
tp Read mt (self NetworkReader) () (data Element, err Error) { /* ... */ }
tp Close mt (self NetworkReader) () (err Error) { /* ... */ }

// This function is polymorphic: it accepts ANY Reader subtype
tp CopyAll mt (self Service) (src Reader, dst Writer) (err Error) {
    // ...
}
```

#### Subtyping Through Abstraction Extension
When abstraction `B` includes abstraction `A`, `B` is a subtype of `A`. Any capsule conforming to `B` is automatically a subtype of `A` as well:

```khayyam
tp Serializer ab {}
tp Serialize mt (self Serializer) (data Bytes) (out Bytes, err Error)

tp VersionedSerializer ab {
    Serializer
}
tp VersionInfo ab

tp Version mt (self VersionedSerializer) () (v VersionInfo)
```

A capsule conforming to `VersionedSerializer` can be passed to any function expecting a `Serializer`. The subtyping relationship is established at the abstraction level through declarative inclusion — no behavior is transferred, only requirements.

#### Covariant Return Types
A narrower produced result can satisfy a wider abstraction only when the call contract preserves type safety for the entire call. The influenced group does not by itself declare a fresh, write-only result: variables in either group are passed by reference and may participate in behavior. Consequently, substituting a method with a `Car` position for one with a `Product` position is not justified solely because `Car` satisfies `Product`. A caller may already hold a different `Product` implementer; the implementation must not observe it as a `Car` before producing a result. A library and its toolchain must establish the relevant initialization, read and delivery contract before such a substitution is accepted. This document establishes no universal result-slot mechanism. Until that contract is specified, narrowed influenced-variable signatures are not demonstrated by abstraction conformance alone.

#### What the Grammar Says About Dispatch
The grammar states nothing about how a call through an abstraction is performed, and offers no syntax to choose: the same polymorphic code may be performed differently at different call sites depending on what is knowable where, and no declaration expresses a preference. That decision, and what it costs at each call site, belongs to the compiler that consumes this grammar — see [Compiler](../../compiler/compiler.md).

### Relationship to Parametric Polymorphism
The relationship between structural subtyping and parametric polymorphism depends on the type systems and translations being compared. ["Structural Subtyping as Parametric Polymorphism" (Tang et al., 2023, OOPSLA)](https://doi.org/10.1145/3622836) studies how row and presence polymorphism can encode structural subtyping for records and variants. It establishes translations for restricted systems and non-existence results for others. Applying those results to Khayyam requires a correspondence between its own typing rules and the calculi studied in the paper.

An abstraction-typed parameter admits each conforming instance through the behavior it declares. This supports reuse, but does not by itself express a type variable shared by multiple positions: two positions both declared `Element` do not thereby require the same concrete implementer, and an `Element` result does not thereby preserve the caller's concrete argument type. Establishing equivalence to a parametric system would require explicit typing rules and a translation preserving the relevant typing and operational behavior. No such correspondence is established here. Parameterized abstractions express some same-type relations; full parametric expressiveness is not claimed from abstraction conformance alone.

### Generic Syntax Elimination: Domain-Specific Containers and the Anemic Domain Model
This section explains domain-specific capsules as behavioral boundaries. Their signatures alone do not establish the safety of a raw storage implementation.

#### Domain-Specific Containers
The framing "domain-specific containers replace generic containers" is misleading if it implies that a `ConnectionList` is a wrapper around `List<T>`. The correct framing is: **a domain concept that happens to use collection-like storage is modeled as its own first-class type**, not as a parameterized storage structure.

The concept "the set of connections managed by this service" is not a `List` variant — it is an independently-modeled concept with its own identity, behavior, and invariants. The fact that it uses a map or list internally is an implementation detail, not its public identity. Application code interacts with the concept's methods (`AddConnection`, `GetConnection`, `RemoveDisconnected`); it never interacts with the underlying storage abstraction.

Raw ADTs are not exposed directly to application logic; domain capsules (`ConnectionList`, `ServiceRegistry`) wrap them. These capsules have public methods that strictly accept and return only the relevant capsule type, and their internal validation rules live directly inside their own methods — exactly where that logic belongs. Where a method needs to accept any implementer of a shared behavior, it refers to the abstraction directly (e.g. `Index(el Element)` rather than `Index[T](el T)`).

The base ADTs (e.g. a raw hash map) act as plain "hosts" — they do not need generic syntax to know their "guest" element's identity; the guest capsule manages its own identity/memory rules.

The following public surface illustrates a domain boundary; its raw-map retrieval body is unverified. In particular, the Get call below is not established as type-admissible by these signatures. A `ConnectionList` capsule wraps a raw map and exposes domain-specific methods whose public signatures name the domain types:

```khayyam
tp ConnectionList cp { container Map }

// The method signature specifies the exact types: ConnectionID as key, Connection as value.
// No generic syntax is needed — the types are explicit in the method contract itself.
tp AddConnection mt (self ConnectionList) (con Connection) (err Error) {
    // TODO::: Add any logic like validation here

    vr conID ConnectionID
    con.ConnectionID()(conID, err)
    self.container.Add(conID, con)(err)
}

tp GetConnection mt (self ConnectionList) (id ConnectionID) (con Connection, err Error) {
    self.container.Get(id)(con, err)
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

**Khayyam's design position:** a compile-time fact is not identity information, and the grammar does not let a type carry it as one. Whether a fact beyond the four Type categories a signature may name belongs in the language at all, and if so through what construct, is an open question for the language — one this document does not settle.

This separates three concerns that generic syntax conflates:

- **Polymorphic reuse** — supported through abstraction conformance where the required behavior and type relations are expressible; full parametric equivalence is not established here.
- **Compile-time facts** (dimensions, layout constraints, optimization hints) — not identity. Whether they are stated through an abstraction a type composes, or left to a tool's rules, is unsettled; either way they are not written into type identity.
- **Rule verification** (dimension and unit compatibility, state machine transitions, protocol constraints) — a rule about an operation, not an identity property of a type. A matrix multiplication requiring compatible dimensions says nothing about what a `Matrix` is.

The remaining work is what the language states about compile-time facts, if anything; that belongs to whichever document owns the question rather than to this polymorphism-focused document.
