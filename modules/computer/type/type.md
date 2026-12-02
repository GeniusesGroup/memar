---
Title: "Type"
Labels: Draft
Start Date: 2026-07-19
ID: 495685
---
# Type

## Abstract
This document is foundational: it declares the layer in which every system's semantics are stated. Any system — a building, a smart gadget, a business, a piece of software — is describable in the language of mathematics, and in this framework that language is type theory. A human language, Persian or English, can say what a system is for; it does not carry the system's semantics. This document is therefore not one framework among several that a system may choose or decline, and every semantic entity is a Type: a semantic entity that has no Type is not an entity this framework can state.

It defines **Type** as a foundational modeling concept: a first-class semantic entity with an explicit identity and a defined contract. The definition is given independently of any specific language — it describes what Type *means* as a modeling decision, not what a compiler requires. A Type represents a named concept in the domain model; its identity is nominal and its purpose is semantic, not structural. The Type model distinguishes Capsule (owned state and behavior), Method (callable behavior), Abstraction (required behavior), Scope (semantic boundary), and Variable Type (an independently named specialization of another Type used as a variable contract). These are roles in the model; explicit inheritance and Abstraction conformance are relations between Type identities, not identity transfer. See [Guide](#how-to-identify-a-type-in-the-domain) for a practical decision framework.

## Introduction

### Motivation
In most programming languages, the word "type" serves the compiler's need to classify data: how many bytes, what layout, which operations are valid. This instrumental view is necessary for machine execution but insufficient for system modeling. When type is reduced to an implementation artifact, the result is what Evans calls the "Anemic Domain Model" — data structures stripped of behavioral meaning, with logic scattered across service layers that the type system cannot verify or enforce.

The concept of Type, before it becomes a language construct, is a modeling concept. It answers the question: "What things in this domain have independent identity and meaning?" This question exists regardless of whether a compiler is present. A domain modeler deciding that "Contract" is a distinct concept from "Document" is making a Type decision — the compiler merely records it.

This document defines Type at that modeling level. The definition holds whatever syntax realizes it, because it describes a concept, not a syntax.

### Type Beyond Programming Languages
Type, as defined in this document, is not introduced by programming languages. A language is one mechanism for expressing Types, not the reason Types exist. A Type exists wherever a system distinguishes one meaningful category of entity from another — a domain model, a business process, a protocol, or an organizational structure can contain Types even where no source code exists to represent them. A language does not create the existence of Types; it expresses a distinction that already holds at the modeling level.

This reach is not limited to systems built out of software. A building, a smart gadget, an organization — anything that distinguishes one meaningful category of thing from another — has Types, whether or not anyone has written them down. There is no system whose semantic entities have no Type, and none that would decline to model itself this way: what the Type names is the entity, and the Type is how this framework states it. Where a system's semantics are described in a human language instead, that description is a report of the system's Types, not a substitute for stating them.

The [Definition of Type](#definition-of-type) below is written to hold independently of any language that realizes it — principles first, language second; how a language realizes these principles is recorded in that language's own documents, not in this base-layer definition.

### Methodology
This document was developed through analysis of existing documents in the Memar project — particularly Modeling, Encapsulation, Abstraction, Inheritance, and Polymorphism — to extract the common concept that underlies them all. The analysis attempted to avoid presuppositions about what Type should be, instead deriving its properties from the principles and decisions already established across these companion documents. Where a claim about Type depends on a specific decision already recorded elsewhere, that dependency is made explicit through a direct link to the companion document rather than restated. Where the evidence from companion documents was insufficient to justify a definitive claim, the question is recorded as unresolved rather than assumed.

This module owns Type's declaration and realization. Other domains use Type by importing it; category home is not a limit on use. Whether something is a concept at all is decided upstream in [Modeling](../../knowledge/modeling/modeling.md) and the modeling workflow — settle whether the concept exists before applying the Type criteria below. Which Type a retained node is stored under is the [`type_is`](edges/type_is/type_is.md) edge owned here (near end: Identifier).

## Explanation

### How to identify a Type in the domain
Not every concept in a domain should become a Type. The following framework provides practical guidance for the modeling decision.

**Should be a Type** when the concept:
- Has independent identity in the domain — domain experts name and reason about it separately.
- Has its own lifecycle — it can be defined, composed, specialized, and evolved independently.
- Has rules or invariants that belong to it specifically.
- Participates in relationships where it is an endpoint with its own identity.

**Should NOT be a Type** when the concept fails these criteria — see [What Is Not a Type](#what-is-not-a-type) for the detailed catalog of exclusions and examples.

**The gray zone**: Some concepts fall where reasonable modelers disagree. The modeling document addresses this directly: an abstraction is justified by an autonomous responsibility and lifecycle, not by the existence of data. A concept may justify an independent Type only when it represents an autonomous concern with its own rules, behavior, lifecycle, validation requirements, or architectural responsibilities. The mere ability to assign a name to something does not automatically justify introducing a separate Type. This criterion — derived from modeling.md's "Concept Existence vs. Model Existence" principle — provides the boundary: the gray zone is resolved by asking not "can we name this?" but "does this carry an independent responsibility?" Illustration: two apartments differing only in color are one Type; the ownership relation between an apartment and a person may itself be a Type, because it carries independent meaning.

**A note on lifecycle**: The term "lifecycle" in this framework does not exclusively mean runtime creation and destruction (create, persist, destroy). For some Type categories — particularly Method — lifecycle encompasses the stages of definition, composition, specialization, and execution. A Method is defined with a signature, composed with other Methods or Types, specialized through receiver attachment, and executed when invoked. These stages constitute a lifecycle, even though a Method is not "created" or "destroyed" in the same way a runtime instance is managed. The framework applies across categories when lifecycle is understood at this level of generality.

**A note on independent identity**: "Independent identity" is a claim about meaning, not about unconstrained existence, and the two are easily conflated. A concept has independent identity when it is named and reasoned about on its own terms — not when it can exist free of any containing context. A parameter has an identity distinct from the Method that declares it (a `Person` parameter is still recognized and reasoned about as `Person`), even though the parameter cannot exist outside that Method's signature. The same reasoning applies to any Type category whose current usage places it inside another construct: containment constrains where the concept may appear, not what the concept means. This distinction matters when applying the framework to categories such as Scope — see [Scope](#scope--type-as-semantic-boundary).

### Definition of Type
A **Type** is a first-class modeled entity with an explicit identity and a defined contract.

**First-class** means Types are named, referable, and composable — they participate in the model as entities that can be passed, referenced, and related, not merely as internal classifications.

**Modeled entity** means a Type exists because of a modeling decision, not because an implementation requires a data classification. The modeling decision identifies something in the domain that has independent identity and meaning. This does not mean every Type must correspond to a physical object — `Order` is a Type even though orders are administrative constructs — but it must correspond to a concept that domain participants recognize, name, and reason about.

**Explicit identity** means a Type has a name and a boundary that distinguish it from other Types, even those with similar structure. This is a nominal position: two Types with identical structure but different names represent different concepts. The implications of this choice are examined in [Type Identity](#type-identity).

**Defined contract** means a Type specifies what it guarantees — its operations, its rules, its valid states, and its relationships — without necessarily specifying how those guarantees are realized. The contract is the interface between the Type's semantic identity and its concrete manifestations.

A Type may contain:

- **Identity**: The name and boundary that distinguish this Type from others.
- **Behavior**: Operations the Type supports, defined by their semantics.
- **Rules**: Constraints, invariants, and behavioral guards. See [Type and Rules](#type-and-rules).
- **Relations**: Connections to other Types. Whether a given Relation itself warrants becoming a Type is a modeling-layer decision made using the same criteria as any other Type — see [Type and Relations](#type-and-relations).
- **Constraints**: Restrictions on valid values or relationships across instances.
- **Documentation**: Knowledge artifacts that support understanding.

#### What Is Not a Type
The definition above establishes the inclusive boundary of Type — what qualifies. An equally important function is the exclusive boundary: what does *not* qualify, even though it may be named, useful, or present in the domain model. This section is the detailed counterpart to the negative criteria introduced in [How to identify a Type](#how-to-identify-a-type-in-the-domain) — it is not a separate set of rules, but the same boundary worked out through concrete categories and examples.

The following are **not** Types:

- **Attributes and values**: A person's age, a product's price, an order's status — these are properties that belong to a Type, not Types in their own right. They derive their meaning from the Type they belong to, and they have no independent identity or contract. This holds unless the domain model explicitly elevates one of these to an independent concern — for example, `Money` may be a Type with its own rules (rounding, currency conversion) even though it functions as a value in many contexts.

- **Implementation mechanisms**: Garbage collection strategies, memory layouts, dispatch tables, serialization formats — these are how Types are realized, not Types themselves. They serve the implementation, not the domain model.

- **Runtime infrastructure**: Threads, sockets, file handles, message queues — these are platform artifacts that a Type may reference or wrap, but they are not Types unless the domain model gives them independent identity and contract. A `Connection` capsule that wraps a socket with domain-specific rules is a Type; the raw socket handle is not.

- **Organizational structures**: Modules, packages, namespaces, directories — these organize Types but are not themselves Types. They are grouping mechanisms that exist for navigation and access control, not for domain modeling.

- **Transient computational states**: Loop counters, intermediate calculation results, temporary buffers — these exist during computation but carry no domain meaning. They are artifacts of execution, not of modeling.

The exclusive boundary matters because Type is a foundational concept, but not every named artifact automatically becomes a Type. The expansion of the Type category should remain conservative: a concept should be admitted as a Type only when the modeling justification — independent identity, autonomous responsibility, defined contract — is clear. Admitting too many concepts as Types dilutes the category, making it progressively harder to distinguish what is architecturally significant from what is merely named. The history of Object-Oriented Programming provides a cautionary parallel: the concept of "Object" once had a clear meaning, but was gradually overloaded to encompass data, behavior, identity, namespace, module, service, and factory — until it became so broad that it lost discriminating power. The Type concept should not follow that trajectory.

### Type Identity
A Type's identity is **nominal** — it derives from the Type's declared name within a context, not from its structure.

Two Types with identical structure but different names are different Types because they represent different concepts. `Age` and `Height` may both be represented as integers, but they are different Types because they mean different things.

Conversely, two Types with different structures but the same name in the same context represent a modeling conflict, not two valid Types. The name, within a context, uniquely identifies the concept.

**Contextual scoping**: The concept "Customer" in a billing context is not the same concept as "Customer" in a shipping context, even though they share a name. A type system must provide a mechanism — modules, namespaces, or explicit context declarations — to scope Type identity.

A context is the [level at which a model is offered](../../knowledge/protocol/protocol.md#who-defines-a-protocol), so two organizations each declaring `Customer` are two Types in two contexts, not one naming conflict.

**The nominal enforcement requirement**: If `Age` and `Height` are nominally distinct Types, the type system must prevent their conflation — you cannot pass an `Age` where a `Height` is expected, even though both share the same representation. If the type system cannot observe this distinction, nominal identity is merely a naming convention, not a semantic property.

**Interaction with structural satisfaction**: A language may realize Abstraction conformance structurally — a Type satisfies an Abstraction when its declared and inherited Methods meet every required signature, without an explicit implementation keyword. Structural satisfaction introduces a tension with nominal identity at the Abstraction layer: a Type might satisfy an Abstraction it was not intended to implement. Nominal identity applies to each Type declaration; structural conformance is a separate relation that may support substitution at an Abstraction-typed position. The language-specific conformance contract owns the signature and intent rules.

### Type vs Implementation Type
A programming language type is one possible representation of a modeling Type. They are not the same thing, and conflating them causes two distinct problems:

**The descent problem**: A single modeling Type may have multiple valid implementation representations. A `Person` Type might be stored as a row in a relational database, a document in a document store, or an object in memory. If the modeling Type is defined by its implementation, it cannot be represented differently in different contexts without losing its identity.

**The ascent problem**: A single implementation type may represent multiple modeling Types. An `int32` can represent an `Age`, a `Height`, a `Temperature`, or a `Quantity` — each of which is a different modeling Type. If the implementation type defines the modeling Type, these distinctions are lost.

The modeling Type is primary; the implementation type is secondary. The mapping from modeling Type to implementation type is a design decision, not an identity. However, this creates a gap that must be bridged: if the modeling Type exists at a different level, there must be a mechanism for mapping between them. What such a mechanism maps is already settled, and settled here rather than left to the mechanism's author. A counterpart across that boundary is either modeled as Types or is not modeled at all: there is no boundary between two type theories, only between a modeled counterpart and an absent one. A counterpart whose entities are modeled as Types is mapped under Memar Types, and a counterpart whose entities are not modeled as Types has no semantic entities in this framework — there is nothing on the far side to convert to, and nothing for a conformance rule to be lenient about. Declaring the counterpart's vocabulary as Types is therefore the mechanism's first requirement rather than one option among several; no second or weaker notion of conformance is introduced at a boundary. The shape of that declaration — how the Types are named, in what form they cross, and what a check against them looks like — belongs to the language that realizes these principles, which is where this document locates it and not here.

#### Stateless Types
**Identity belongs to the type system.** The answer to "which concept is this?" MUST be determinable from the Type alone, at definition time — never by inspecting runtime data. The framework, as the architectural authority over the language ([Framework](../../../modules/knowledge/framework/framework.md)), assigns identity to the type system's responsibilities; data's role is variation between instances of the same concept, not distinction between concepts. Every value in a realized system serves exactly one of three roles, and each role has exactly one home:

| Responsibility | Home | Verifiable at |
|---|---|---|
| Identity — which concept is this? | The type system (the Type itself) | Definition time |
| Behavior — what can it do? | Methods on the Type | Signature at definition time, execution at runtime |
| Data — what values does this instance carry? | Instance state (fields) | Runtime |

Confusing the roles forces one mechanism to simulate another: identity simulated as data cannot be checked at definition time, behavior simulated as data cannot vary between instances, and data simulated in signatures cannot be expressed in contracts.

Modeling justifies a Type by independent responsibility, not by the presence of data (see [How to identify a Type](#how-to-identify-a-type-in-the-domain)). It follows that a concept carrying no per-instance state — every distinguishable fact about it fixed at definition time — is still a Type whenever domain participants name and reason about it on its own terms: a failure condition (`ErrNotFound`), a permission (`PermissionDeleteAccount`), a lifecycle status (`StatusArchived`). Nominal identity then imposes a hard requirement on any realization: each such Type MUST be carried as its own named entity. The requirement is not arbitrary — a static concept has no per-instance data in which identity could meaningfully live, so the Type itself is the only identity mechanism left; demoting it to runtime data inside a shared container leaves nothing else answering "which concept is this?". Representing such concepts as a name field, tag value, or string constant within one generic implementation type (for example, a generic error capsule initialized with `"ErrNotFound"`) is the ascent problem in its most consequential form — a single implementation type silently standing in for many modeling Types — and it demotes identity checks from definition time to runtime value comparison, outside the type system's guarantees entirely.

Two boundary clauses complete the rule. First, the converse guards against over-splitting: where instances of *one* Type vary, that variation is data — fields on the Type's realization — not new Types. Second, neither structural similarity nor structural difference between realizations creates or dissolves Type identity; both questions were settled at the modeling layer (see [Type Identity](#type-identity)). Family resemblance to known static-concept families (errors, capability identifiers, status codes) is likewise not itself a qualification — each candidate still passes through the modeling test, and a status label that carries no independent responsibility remains an attribute of its owning concept, not a Type of its own.

Java assigns each failure concept its own exception class — the closest mainstream validation of type-per-concept identity. Its weaknesses lie in the exception mechanism Memar rejects (implicit stack unwinding, catch blocks at arbitrary distance), not in the identity model. Rust and Swift group failure concepts as enum variants within error types: identity sits in a runtime tag rather than in the Type itself, a trade-off they accept in exchange for exhaustiveness checking over grouped failure families. More broadly, across language communities whose official philosophy rejects type-level identity, practice drifts toward it anyway — developers define custom types once sentinel strings prove insufficient, lint rules emerge to distinguish identity-as-data from identity-as-Type, and richer comparison mechanisms approximate what the type system would have provided natively. That drift is evidence the need is real and widespread: explicit type identity keeps each failure concept independently addressable while implementation mechanisms vary.

### Categories of Type
Types may participate in different domain roles. A role states what responsibility a Type fulfills; it does not by itself establish inheritance or conformance. The role contracts are owned by their respective modules:

| Type role | Domain owner | Core responsibility |
| --- | --- | --- |
| Variable Type | [Type Variable](../type-variable/type-variable.md) | Names a variable contract through a distinct Type identity |
| Capsule | [Type Capsule](../type-capsule/type-capsule.md) | Defines an encapsulation boundary and its owned state and behavior |
| Method | [Type Method](../type-method/type-method.md) | Defines callable behavior as an independently identified Type |
| Abstraction | [Type Abstraction](../type-abstraction/type-abstraction.md) | Defines a contract that other Types may satisfy |
| Scope | [Type Scope](../type-scope/type-scope.md) | Defines a semantic boundary for names, relations, ownership, or visibility |

These roles share the Type identity and contract model below. Their detailed responsibilities and relationships belong to their owners, rather than being restated here.

#### Type Roles and Type Inheritance
The roles defined within the Type model are not an inheritance taxonomy. A particular Type may explicitly inherit another Type's declared contract and structure; this relation does not make all Types in a role a subtype of one another.

A Capsule is not automatically a specialization of an Abstraction. An Abstraction is not a specialization of a Method. A Method is not a specialization of a Scope. Each role exists because it fulfills a distinct semantic responsibility. A declared Type-inheritance edge may connect independently identified Types, and a Type may separately satisfy an Abstraction.

Relationships between categories are expressed through participation, ownership, visibility, composition, satisfaction, or other semantic connections — not through parent-child classification.

This distinction is important because role membership alone does not establish substitutability. Type inheritance is explicit and preserves both identities; Abstraction conformance is judged against the Abstraction's contract. Either relation can support substitution where the declared contract permits it.

Understanding a category should not require understanding its position in a hierarchy. Each category must remain meaningful and well-defined in isolation.

This principle — graph of semantic relationships, not inheritance hierarchy — extends beyond the Type model. It reflects a foundational modeling decision: concepts are connected through explicit semantic roles, not through taxonomic classification. This same principle is expected to apply across the broader Memar modeling framework and is likely to be reflected in companion documents such as [Modeling](../../../modules/knowledge/modeling/modeling.md) and [Terminology](../../../modules/knowledge/terminology/terminology.md).

#### Capsule — Type with Owned State
A Capsule is a Type role for an encapsulation boundary that owns declared state and behavior. Its contract is defined by [Type Capsule](../type-capsule/type-capsule.md); Khayyam's syntax is described in [Capsule in Khayyam](../khayyam/encapsulation/encapsulation.md).

#### Method — Type as Callable Behavior
A Method is a Type role for independently identified callable behavior. Its contract and ownership are defined by [Type Method](../type-method/type-method.md); Khayyam's declaration and call forms are described in [Method in Khayyam](../khayyam/method/method.md).

#### Abstraction — Type as Specification
An Abstraction is a Type role for a contract that other Types may satisfy. Its requirements, composition, and conformance relationship are defined by [Type Abstraction](../type-abstraction/type-abstraction.md); Khayyam's syntax is described in [Abstraction in Khayyam](../khayyam/abstraction/abstraction.md).

#### Scope — Type as Semantic Boundary
A Scope is a Type role for a semantic boundary. Its meaning is independent of a particular placement in source; the role contract is defined by [Type Scope](../type-scope/type-scope.md), and Khayyam's source form by the [Scope syntax](../khayyam/khayyam.md#scope).

#### The Relationships Between Categories
Type roles are not a universal inheritance chain. Explicit parent relations and conformance relations connect particular Type identities:

| Relation | From → To | Nature |
| --- | --- | --- |
| inherits | child Type → declared parent Type | the child retains its identity while relating to the parent's declared contract |
| owns | Capsule → declared members and behavior | encapsulation relation defined by Type Capsule |
| attaches to | Method → receiver Type | callable behavior is associated with its owner under Type Method |
| composes | Abstraction → Abstraction | requirement composition defined by Type Abstraction |
| conforms to | Type → Abstraction | meets that Abstraction's contract under its conformance relation |

Role labels alone imply neither inheritance nor conformance. A declared inheritance relation preserves both Type identities; conformance is a separate judgment against an Abstraction's contract. The owning role modules define the other relations and their conditions.

#### Why These Type Roles?
Not every concept that participates in the Type model earns its own role. A role is justified when it represents an independent responsibility not already expressed by specialization, composition, or usage of an existing role. The current roles are Variable Type, Capsule, Method, Abstraction, and Scope; their responsibilities are defined by their owning modules.

Concepts such as Rule, Relation, Protocol, Workflow, and Policy depend on Types, and some of them may themselves warrant becoming Types (see [How to identify a Type](#how-to-identify-a-type-in-the-domain)); that judgment is independent from the set of Type roles.

The role set remains open to revision. A concept's role must be supported by independent domain responsibility, not by the existence of a language keyword.

#### Type Categories vs Language Keywords
Programming languages introduce many top-level constructs — `struct`, `class`, `record`, `union`, `interface`, `trait`, `namespace`, `module`, `package`, `enum`, `concept`, among others. The existence of a dedicated keyword in a language does not imply the existence of a distinct foundational concept. Several of the most common keywords above are, on inspection, specific realizations of a category this document already covers:

| Common keyword | Typical role | Type category |
|---|---|---|
| `struct`, `class`, `record`, `entity`, `value object` | owns state and behavior | Capsule |
| `interface`, `trait`, `contract`, `concept` | pure behavioral specification | Abstraction |
| `function`, `procedure`, `routine`, `handler` | callable behavior | Method |
| `namespace`, `module`, `package` | boundary of visibility, ownership, or isolation | Scope |

This mapping is not exhaustive and not a claim that every keyword in every language reduces cleanly to one of these roles. A construct like `union`, for instance, is arguably closer to an implementation strategy for representing overlapping state than to a modeling role, and this document takes no position on it. The claim is narrower and specific to the rows above: a language keyword does not itself establish a Type role or an inheritance relation.

Rust's struct/trait distinction parallels Capsule/Abstraction, but Rust treats functions as separate from the type system. OCaml's structure/signature distinction is similar but also separates functions from types. This model's Method-as-Type is a genuinely different position — closer to Smalltalk's "everything is an object" but with explicit type categories rather than a single uniform concept.

### Type Metadata
Types accumulate auxiliary concerns beyond their core contract — access to state and to invoked behavior, implementation intent visible to tooling, human-facing names and documentation across languages. This section records three such families because they recur constantly; it does not claim they are the only ones, and new families are expected. Every family receives the same treatment regardless: its carrying answer is chosen between ordinary first-class constructs and companion artifacts — never new declaration forms. Each family below states the concern, the carrying answer, and why a new declaration form was rejected.

#### Access
Whether for state or for behavior, access expectations are part of the Type's own definition. Encapsulation by construction keeps everything inside a Type's boundary inaccessible from outside; interaction happens through the Type's methods, and each method governs the level at which it permits invocation — a behavior may be callable broadly or restricted to specific callers, exactly as a field may be exposed or held internal. A declared access marker such as "private" therefore adds nothing the model lacks: it restates structurally enforced facts in the declaration, and worse, its existence implies that openness were the default requiring explicit closure — when this framework's default is precisely the opposite. Every member being internal unless deliberately exposed is not a modifier to declare; it is the standing rule of the boundary itself.

#### Implementation intent
Types under active development often need tooling assistance before they are complete: generating repetitive members against an Abstraction's requirements, reviewing partial progress, or reserving a contract slot ahead of implementation. Structural conformance alone cannot provide this signal — an unfinished Type does not yet satisfy anything, so there is nothing for a tool to detect. The framework's answer is that implementation intent is carried by an ordinary first-class construct of the Type's own definition, never by a declaration form, giving tools a uniform, discoverable marker ahead of completion.

Requirements of this kind vary by circumstance and multiply quickly — one effort needs pre-completion signals, another wants completeness checking, another wants capability tagging — so folding them into the declaring vocabulary taxes every reader of every definition to serve whichever family arrived first: the coloring cost of a crowded surface. Recorded precedent adds a second rejection ground: declaration-form routes add ceremony without stronger guarantees than plain constructs, because a deliberate actor can misstate intent through a declared marker exactly as easily as through a method — the form buys restriction in name only.

#### Human-facing identity
Where a system is multilingual — or consumed across several realizations — a Type's identity does not stop at its functional contract. Its localized names, UI labels, human-readable documentation, and localized descriptions of its behaviors and failures belong to the Type itself.

For example, a command called `initialize` might use `init` as an abbreviation and accept `initialise` or `create` as aliases. Such names can also be used by another type; the abbreviation or alias alone does not establish a unique identity. A particular interface might accept those aliases without suggesting them in completion; that choice belongs to the interface.

The pathology this refuses is familiar. A single concept ends up described in four disconnected places: its behavior in one layer, its validation re-expressed in another, its display strings in translation files keyed by string lookup somewhere else entirely. Each copy drifts on its own schedule; interfaces desynchronize from types, boilerplate accumulates with every new consumer, and the single source of truth quietly dies while every party believes they hold it. This framework attaches the whole stack to the Type instead: human-facing metadata is part of the Type's definition and has one source, kept apart from the functional contract so that contract remains uncluttered, while the association stays mechanical rather than merely conventional.

Because this metadata is a first-class part of the Type's definition, consumers do not maintain parallel mappings: every consumer reads it from where it lives, and localized text reaches the end user driven by the Type itself — zero-redundancy alignment between what the system is and what the user sees. Every further realization receives the same identity from that one source rather than restating it. External lookup tables keyed by string are rejected as the direct cause of the fragmentation above, not merely a less convenient alternative — the same reasoning that distinguishes this from schemes that tie strings to a Type yet still leave them external resources resolved by lookup rather than first-class parts of the definition.

A real cost is accepted knowingly: tight coupling means even a wording change by a translator is a change to the Type's definition — though never to its functional contract.

The pattern across the recorded families is deliberate and generalizes: metadata requirements are circumstance-dependent, open-ended, and specific to each family, while the vocabulary every definition is written in is closed and shared by everyone. When a family not covered here appears, the question is never "what new declaration form should express this?" but "which explicit carrier fits it — a first-class construct or a companion artifact?". Metadata is content; the declaring vocabulary stays minimal.

#### Complexity claims
Resource-growth claims are human-facing contract information carried with the Type's existing language companion, not a new filename or declaration form. A claim distinguishes a guarantee of the Type contract from an estimate or analysis of one realization.

### Type and Modeling
Because Types represent semantic entities, defining a Type is a modeling decision rather than merely a programming decision.

A Type should correspond to a meaningful concept in the domain model, not simply to a convenient collection of data fields. Before defining Types, the modeler must identify the concepts, boundaries, identities, and relationships that exist in the modeled reality. A Type is the result of correct modeling, not a replacement for the modeling process. This document depends on the principles defined in [Modeling](../../../modules/knowledge/modeling/modeling.md), especially the "Modeling Before Implementation" principle.

The modeling document establishes that the output of modeling is a set of abstractions, concerns, relationships, and supporting documents — not capsules. Capsules are implementation-level realizations. This means the modeling phase identifies Types at the Abstraction level first; the Capsule level comes later, during architecture and implementation. The Type concept spans both levels, but the modeling decision that justifies a Type's existence operates at the Abstraction level.

Ownership flows one way across these levels. Modeling identifies a concept and its boundary; the Type represents that concept and becomes the boundary behavior hangs from; implementation-level principles — Explicit Behavior Ownership, [below](#explicit-behavior-ownership) — preserve that boundary rather than replace the modeling that produced it. When a behavior's ownership is ambiguous in code, the root cause usually lies upstream: a modeling step that failed to identify the correct Type for the concept. Ambiguity discovered at implementation time is therefore a modeling defect surfacing, not an implementation problem to patch locally.

### Generics and Ownership Ambiguity
Generic Types provide reusable structure or behavior; reusability alone does not decide which domain Type owns a collection, its policies, or its operations. When a collection has domain meaning and behavior, give that responsibility an explicit domain Type. A generic container may remain an implementation or lower-level storage contract, but it does not replace the Type that owns the domain relationship.

This distinction does not reject generic Types as a category. It asks whether a generic contract expresses the domain responsibility consumers need, or only a reusable mechanism. The choice belongs to the modeled domain, not to the container's syntax.

### The Ownership Graph
Types relate through explicit ownership and use. A Type that owns state controls how that state is observed or changed through its contract; another Type does not gain direct access merely because it aggregates or refers to the owner. Behavior that crosses the boundary is expressed through an operation owned by the Type whose state or rule it uses.

The relation between Types remains separate from their identities. A consumer may compose several Types and delegate to their Methods without acquiring their internal state. This is a Type-ownership boundary, not a memory-layout or runtime-reference rule.

### Explicit Behavior Ownership

Every method has one definition owner. A Type's available method surface is determined by its source declarations and explicit Type-inheritance relations. When a child Type inherits a method, the method remains owned by its declaring Type; the child does not receive a second copied definition. The declared inheritance edge explains why the method is callable on the child and gives readers and tools a navigable route to its source.

Method ownership and availability must be explicit and recoverable. The shared Type model states who owns a Method and how an explicit Type relation exposes it; a language realization defines its lookup and override mechanics.

Type inheritance does not merge Type identities or duplicate method ownership. Similar structure alone creates no inheritance relation. A Type gains inherited members only through an explicit parent declaration. A method body remains at its original owner; inherited calls do not copy or synthesize source definitions.

The requirements and satisfaction relation of an Abstraction belong to [Type Abstraction](../type-abstraction/type-abstraction.md). This document relies on that relation without restating the Abstraction role's contract.

This contract permits inherited behavior while retaining one authoritative definition per Method. A consumer must be able to distinguish the Type that makes the Method available from the Type that owns its definition.

### Structure Is Fixed by Definition
Memar expresses the principle **a running system executes its definition and never establishes structure**. A system's [Structure](../../../modules/knowledge/system/system.md#structure) — in [System](../../../modules/knowledge/system/system.md)'s sense, the set of capabilities and constraints it exposes and enforces, explicitly not the arrangement of its parts — is established at definition time, carried by the Types the definition declares. What a running instance holds are instances: values of defined Types, exercising capabilities the definition established. The instance is not a site of definition — no concept introduction, capability increase, or constraint change can be minted into a running system; every such change is a change to the definition and enters execution only through a new realization of it.

The principle is the structural twin of Explicit Behavior Ownership, above: EBO governs *whose* behavior is visible in source — one owner per method — while this principle governs *when and where* the system's structure may come into being: definition time, in the definition; never execution time, in the instance. Both draw the same line from the identity model: structure minted at runtime would be structure carried as data — the ascent problem at system scale, with identity ([Stateless Types](#stateless-types)) and capability alike demoted from decided to merely encountered. Configuration and deployment infrastructure carry the same principle one layer out — they are part of what delivers a definition to execution — and their working-out is owned by the framework's protocol documents; this document states the type-level rule they realize, not their own.

Three boundary clauses keep the separation precise. First, **selection is execution**: deferring to runtime the choice among established alternatives — dispatch among a closed set of conforming implementations, branching among compiled paths — is not structural change; the closure was fixed at definition time, and only the value choosing within it is runtime material. Second, **inputs are data**: a runtime value parameterizing defined behavior (user text, request payloads, parameters whose vocabulary is itself a defined Type) exercises the definition; it does not extend it. Third, **platform consumption is not structure acquisition**: a deployed system operates on infrastructure and consumes other systems' services through interfaces its own definition names; what the platform beneath does to serve those calls is that other system's Structure being exercised, not this system's Structure changing. The clauses exclude one thing only — any mechanism whose operation establishes this system's Structure while it runs.

### Type and Rules
A Type may own rules that define valid states and behaviors. Two framings keep this honest. First, a rule exists at the modeling level: it is domain knowledge stated as a constraint or valid-behavior description, and implementation code merely executes it — the checking code is one realization, not the rule itself. Second, ownership follows the concept constrained: rules belong to the Type — or the Relation — that owns the concept they govern, and where a constraint originates outside a resource, Modeling's constraint-ownership principle ([Constraints Belong to the Constraining Concern](../../../modules/knowledge/modeling/modeling.md#constraints-belong-to-the-constraining-concern)) places it on the constraining concern rather than duplicating it onto each affected party. However, the term "rules" covers several distinct concepts that should be separated:

**Type Invariants** are state properties that must hold for all valid instances of the Type. They can be checked by inspecting a single instance. Example: `balance >= 0`. These correspond to Eiffel's class invariants.

**Constraints** are relational properties that restrict valid values or relationships across multiple instances. They involve more than one instance. Example: "SSN is unique across all Persons." Constraints cannot be checked by inspecting a single instance — they require a broader context.

**Behavioral Rules** govern state transitions — what operations are valid given the current state. Example: "Cannot ship a cancelled Order." These are transition guards, not state properties. They correspond to Eiffel's preconditions and postconditions.

**Business Rules** are domain-specific policies that may vary across deployments, contexts, or time. Example: "Discount cannot exceed 50%." Business rules are often the most volatile category — they change when policies change.

Conflating these categories under a single "rules" concept creates ambiguity. Is "SSN is unique" a rule of the `Person` Type? It involves all Persons, not just one. Is "Discount cannot exceed 50%" a permanent part of the `Order` Type, or a configurable policy? Separating them makes the ownership, checking strategy, and volatility of each explicit.

What Eiffel's Design by Contract teaches: invariants are checked at class boundaries; runtime contract checking is the default because compile-time verification is undecidable in general; and the Liskov Substitution Principle creates a formal relationship between type hierarchies and rule hierarchies.

What dependent and refinement types teach: the strongest possible integration of rules and types dissolves the distinction entirely — a rule *is* a type. This is powerful but comes at high cognitive cost. Refinement types (LiquidHaskell) provide a practical middle ground limited to SMT-decidable predicates.

### Concepts Outlive Their Labels
A recurring failure in the ecosystem's discourse is rejecting a *concept* by rejecting its *label* — discarding the wrapped insight along with the naming tradition it arrived in. The Type model's own position requires the opposite discipline: a concept is judged on what it does for the model, and its prevailing label is only the historical packaging it came in.

The sharpest current case is the functional-programming communities' rejection of object-orientation, which frequently extends to the concepts the OO tradition's vocabulary carries — aggregation, encapsulation, inheritance-as-practiced. The rejection of the vocabulary is understandable: OO's labels arrived bundled with practices worth rejecting (behavior transfer, deep inheritance trees, mutability as default). But the concepts are not the bundle. **Encapsulation, specifically, is not an OO invention that FP may decline — it is a precondition of the Type model itself**: a primitive value that cannot hold its own invariants, that anyone may mutate from anywhere, cannot even serve as the base of a type system. A language without encapsulation cannot define its own `Bool` with the guarantee that it stays `True` or `False`. This is not a hypothetical: the record shows FP-heritage languages growing per-language encapsulation and access-discipline mechanisms as their systems scaled — the concept was declined by name and then re-admitted by need, which is the pattern this document names *concepts outliving their labels*.

The same discipline applies in the other direction, and the framework's own positions exercise it: [Modeling](../../../modules/knowledge/modeling/modeling.md) rejects the *aggregate-root* pattern while keeping aggregation as a composition outcome; the framework's protocol documents reject the memory/storage dichotomy's *vocabulary* while keeping both retention needs as properties. For every label, ask which concept it wraps, whether that concept survives independent of the packaging, and what explicitly replaces the packaging's function.

### Type and Relations
A Relation connects Types to one another, but it is not itself a fifth Type category alongside Capsule, Method, Abstraction, and Scope. A Relation presupposes the existence of the Types it connects — it cannot be defined without them — and so it operates one layer above the concern this document addresses: what qualifies as a Type, and what a Type is made of.

This matters because graph-based domain models — the tool Memar uses for domain discovery, where both Nodes and Edges may carry independent meaning — are *consumers* of Type at a higher modeling layer, not part of Type's own definition. An `Employment` relation between `Person` and `Company` may itself need to become a Type once it has properties like start/end dates or status, but that decision is made using the same criteria as any other Type (see [How to identify a Type](#how-to-identify-a-type-in-the-domain)); it does not require a separate "Relation" category to exist first.

## The Type Module
This document also states what every realization of a Type carries so that the rest of a system can identify it, describe it to people, and know where it stands in its life: the protocol through which identity, human-facing details, and life-cycle position are carried and read. It binds every realization whatever its language, and how a language realizes it belongs to that realization.

### Why the Type Module Exists
A Type identified in one place, described in another, and versioned in a third drifts apart: the identifier a process compares, the text a person reads, and the record of whether the Type is still supported each change on their own schedule, and no party can tell which copy is authoritative. [Human-facing identity](#human-facing-identity) names this failure for human-facing metadata. This module gives each of these concerns one home, on the Type itself.

### How the Type Module Is Derived
The requirements are derived downward from this document's model of Type — its nominal identity, its rule for stateless Types, its Type metadata, and its principle that structure is fixed by definition — and from what a consumer already reads off a Type, chiefly [The Error](../../process/error/error.md), which composes this module's identity, life cycle, and details. Where neither supports a requirement, this document does not state it.

### What this module owns
This module owns Type as a concept and the protocol a Type is stated through: what identifies a Type, what describes it, what life-cycle position it holds, and how a consumer reads them. A collection of Types — how many a system holds, and how one is found among them — is a different subject from a Type and is not owned here.

### Identity in the Type Module
A Type answers "which Type is this?" from its authoritative declaration ([Stateless Types](#stateless-types)). Its identity follows the [complete identifier contract](protocol/identifier.kh), exposed through [Identifiers](protocol/identifiers.kh), and generation belongs to [Identifier](../../identity/identifier/identifier.md).

The same published declaration retains its identity wherever its SDK or another realization is used. Changing the connection destination selects another organization serving that contract; it leaves the contract identity unchanged. Bundle admission checks the delivered SDK dependency closure through [Types](../types/protocol/types.kh). Human-facing naming and implementation details can evolve while the shared contract remains compatible. An incompatible successor is a distinct Type identity.

### Type details and human-facing identity
A Type's human-facing identity — its localized names, labels, documentation, and localized descriptions of its behaviors and failures — belongs to the Type and has one source ([Human-facing identity](#human-facing-identity)). This module carries it as the Type's details:

- **About the Type in general**, for someone inspecting or managing it independently of any occurrence: the domain it belongs to, a one-line summary, and a longer overview.
- **About an occurrence**, for whoever meets one at the moment it happens: what the end user should do next, and what the developer or integrator should do next.
- **About the Type's own record**: the date it was issued, the date it expires, and the Type that replaces it, where one does.

Details are written for people, so what they say is vetted when the Type is defined: a detail can disclose how a system works, how to reach it, or something about its users, and each of those can be exploited.

The human-facing details are kept in companion content units of the Type — one per required human language, addressed like any other unit and included in the owning module's composition for the Type. Storage may project them with a shared base name qualified by language; that naming is a filing convention, not ownership by adjacency. They are never written inline in the functional definition, and never kept in external translation maps keyed by string lookup. A translator must be able to change their wording without a developer round-trip and without a full development environment, and such a change can never touch the functional definition; the tooling and workflow around a realization are what make that possible. A realization defines how that metadata is carried.

### Type life cycle
A Type holds a position in its own life cycle — where its definition stands between first release and the end of its support — and that position is part of what a consumer reads off it. It records the standing of the Type's definition among its consumers, not a stage of its use; any lifecycle of Method execution belongs to Type Method. The issue date, expiry date, and replacing Type among the Type's details belong to the same record.

[The Error → Composition](../../process/error/error.md#composition) already relies on four positions: `Experimental`, `Stable`, `Deprecated`, and `EndOfLife`. The set of positions this module requires is not yet stated, so no realization's list of positions is normative.

### Reading a Type
What a consumer may observe of a Type through this module is its identity, its details, and its life-cycle position, and the module offers reading operations over each of them and no operation that changes any of them.

### Crossing implementation languages
Where a Type is consumed in more than one implementation language, its identity and its details reach the other languages through output generated from the one source. They are never re-declared or re-translated there, and adding a language means generating again. Presentation layers, gateways, and generated bindings read the details from where they live, and keep no parallel mapping of their own.

### Declaring Implementation Intent
A Type under construction that wants tools to scaffold it declares the Abstraction it targets through an ordinary construct of its own definition, as [Implementation intent](#implementation-intent) requires: it composes an intent-declaring Abstraction, or exposes a plainly named Method announcing the target. The protocol for that declaration is [Implements](../type-implements/implements.md); the checkable conditions are the Type Implements contract. This module does not restate them.

### Realization
This module is realized in this folder; the names of its declarations are that realization's own. A collection of Types is realized separately, at [`modules/computer/types/`](../types/).

### Realization folder

This directory contains the shared Type contract and its realization-specific protocol, identity, details, and lifecycle artifacts. The Type role modules own role-specific meaning; [Types](../types/) owns the collection of Type identities.

#### Membership criterion

A document belongs to the Type domain when it defines the shared meaning or contract of Type identity, Type metadata, or the common Type protocol. A role-specific contract belongs to the corresponding Type role module.

#### What does not belong here

- **A collection of Types.** A container or registry over Type identities belongs to [`modules/computer/types/`](../types/).
- **A Type role's full contract.** Variable Type, Capsule, Method, Abstraction, and Scope responsibilities belong to their respective Type role modules, linked from [Categories of Type](#categories-of-type).
