---
Title: "Type"
---
# Type

## Abstract

A Type is an identified domain concept with a contract. This document defines the shared Type model; each role owns its specific responsibility and contract. The model is independent of a particular programming language or representation.

## Introduction

### Motivation

A model needs stable identities and contracts before choosing code, storage, or language constructs. If an implementation shape is treated as the concept itself, distinctions disappear when the representation changes or is shared by several concepts. Type gives a modeled concept an identity and states what remains true across its realizations.

### Type beyond programming languages

Type is a modeling concept, not a property introduced by a programming language. A domain model, business process, protocol, organization, building, or software system can distinguish meaningful concepts before any source code exists. A language is one mechanism for expressing Type identities and relations; it does not decide which concepts the model contains.

This module defines the Type layer. It does not replace Modeling: upstream modeling decides whether a concept exists and what responsibilities and boundaries it has. Type gives a retained concept an explicit identity and contract.

### Methodology

Type is a first-class semantic entity in this model. A human description can explain a concept's purpose, but the Type contract is where the system's named semantic identity and relations are stated. The criteria below help decide when a concept deserves a separate Type; they do not turn every name, value, or implementation artifact into one.

## Explanation

### How to identify a Type in the domain

A concept is a candidate Type when it has a responsibility and identity that domain participants can name and reason about on its own terms. The following questions help test that boundary:

- **Identity:** Can the concept be distinguished from other concepts even when they share the same representation?
- **Lifecycle:** Can it be defined, composed, specialized, or evolved as a concept in its own right? Lifecycle here is broader than runtime allocation and destruction. A Method, for example, can be defined, composed, specialized through an owner relation, and executed.
- **Rules:** Does it own rules, invariants, or constraints that belong specifically to this concept?
- **Relations:** Does it participate as an independently identified endpoint in meaningful relations?

No single question is sufficient by itself. A separate Type needs an autonomous responsibility, not merely a convenient name or a data structure. Modeling owns the decision that the concept exists; this Type model describes how an accepted concept receives identity and a contract.

For example, two apartments that differ only in paint color may remain instances of one modeled Type, with color as data. A relation between an apartment and its owner may deserve its own Type when it has independent meaning, lifecycle, or rules. The distinction is about responsibility and identity, not the fact that either can be represented as data.

Containment does not disprove independent identity. A parameter can be meaningful as a named Type even though it appears only within a Method signature; the containing Method limits where it is used, not what the named Type means.

### Definition of Type

A Type is a first-class modeled entity with explicit identity and a defined contract.

- **First-class** means the Type is named, referable, and composable in the model. It can participate in relations instead of serving only as an internal classification.
- **Modeled entity** means it exists because the model identifies a concept with independent meaning, not merely because an implementation needs a data classification. An administrative concept such as Order may be a Type even though it is not a physical object.
- **Explicit identity** distinguishes one Type from another, including Types with the same structure or representation.
- **Defined contract** states what users of the Type may rely on without forcing one storage layout or execution mechanism.

A Type contract may state:

- identity and human-facing description;
- behavior and valid states;
- rules and constraints;
- relations to other Types;
- documentation that explains the contract.

The owning Type role and related domains determine which of these concerns apply and how each is checked.

#### What Is Not a Type

A name, value, implementation feature, or runtime facility is not automatically a Type. It becomes a Type only when the model gives it independent identity and responsibility.

- **Attributes and values:** A person's age, a product's price, or an order's status are normally properties of another Type. Money may warrant its own Type when it carries rules such as currency conversion or rounding; being represented as a value does not rule that out.
- **Implementation mechanisms:** Garbage collection, memory layout, dispatch tables, and serialization formats describe realization choices. They are not domain Types merely because a Compiler or runtime names them.
- **Runtime infrastructure:** A raw socket or file handle is not automatically the same concept as a domain Connection. A Connection Type may own rules and behavior around the infrastructure it uses.
- **Organization and navigation:** A directory, package, or source file may organize Type declarations without thereby being a domain Type.
- **Transient computation:** A loop counter, intermediate calculation result, or temporary buffer is not a Type merely because it receives a local name.

This boundary should remain discriminating. Making every named artifact a Type weakens the ability to tell an architectural concept from a representation or temporary value. At the same time, dismissing a concept because it is “only data” can erase a real domain responsibility. Apply the identity and responsibility test in both directions.

### Type identity

Type identity is nominal in this model: distinct Type definitions remain distinct even if their structure or implementation representation matches. A Type's stable identity is carried by its [Type_Identifier](protocol/identifier.kh); a human-readable name helps people refer to it but is not a replacement identity. [computer/types registry operation Types.GetByID](../../computer/types/protocol/types.kh) looks up a registered Type definition by that identifier.

Age and Height may both use an integer representation and still be distinct Types because they mean different things. Conversely, two definitions that claim the same name within one offered model context but represent different concepts reveal a modeling or naming conflict; they should not be merged merely because the structures match.

Identity is scoped by the context in which a model is offered. A billing model's Customer and a shipping model's Customer may be distinct concepts with the same local name. The model's module and inclusion contract determines how such identities are made visible and distinguished. Importing a Type makes an existing identity available; it does not create a second Type identity.

Nominal identity is a semantic property only when the system preserves it through lookup and use. If a value expected to have Type Age can be silently treated as Height solely because both happen to use the same representation, the declared distinction is not being enforced at that boundary. The realization must preserve whatever identity guarantees the Type contract promises.

Abstraction satisfaction is a separate relation. A Type may structurally meet an Abstraction's requirements without becoming identical to that Abstraction; see [Type Abstraction](../type-abstraction/type-abstraction.md). The Abstraction contract and language/tooling contracts determine which uses of that relation are allowed.

### Type vs Implementation Type

A modeled Type and its implementation representation are not the same identity.

**One concept, several representations:** a Person Type may be stored as a relational row, a document, or an in-memory object in different realizations. Its identity is not replaced each time the representation changes.

**One representation, several concepts:** an integer representation may encode Age, Height, Temperature, or Quantity. Their shared representation does not make those concepts interchangeable.

The mapping from a modeled Type to a representation is a design choice made by a realization. A representation must preserve the guarantees of the Type contract at the boundary where it is used. This model does not prescribe a universal conversion mechanism or declare that every implementation artifact on the other side of a boundary is itself a domain Type.

### Stateless Types

A concept can have identity even when its instances carry no distinguishing state. Whether the concept warrants a Type is still a modeling decision: it needs independent responsibility or meaning, not merely a constant spelling. Three useful cases to examine are a particular missing-resource condition such as ErrNotFound, a permission such as PermissionDeleteAccount, and a lifecycle status such as StatusArchived. Each is only a candidate: a message may vary as data, a permission may be a policy decision, and a status may be an attribute unless the domain gives it an independent contract.

Keep these roles separate:

| Responsibility | Contract location | Typical checking point |
| --- | --- | --- |
| Which modeled concept is being named | Type identity | Type definition and lookup |
| What the concept may do | Methods and related behavior contracts | Signature analysis and execution |
| What varies for one instance | Instance data and value contracts | Runtime or another owning layer |

The table distinguishes responsibilities; it does not prescribe one runtime representation. A realization may encode a fixed concept in another representation only if that representation still preserves the distinct Type identity at every boundary where the model promises it. Storing several concepts as unlabelled values in one shared representation would erase that distinction; [Identity at Definition Time](rules/identity-at-definition-time/identity-at-definition-time.md) explains why a runtime tag is not a substitute for the modeled identity.

The converse guards against over-splitting: variation among instances of one modeled concept is normally data, not a new Type for each value. A status label with no independent responsibility may remain an attribute; a permission or failure concept with independent rules may merit its own identity. Family resemblance alone does not decide the model.

When a domain distinguishes two failure conditions as independent concepts, storing their names as strings or tags inside one generic failure value moves that distinction into runtime data. It prevents the Type contract from expressing the distinction directly at definition time. Identity policy therefore matters before representation is chosen: a failure's message and parameters may vary as data, while the failure concept itself remains a named Type when it has independent identity and responsibility.

### Categories of Type

A Type may participate in different roles. A role names a responsibility; it does not create inheritance, conformance, ownership, or substitutability by itself.

| Type role | Domain owner | Core responsibility |
| --- | --- | --- |
| Variable Type | [Type Variable](../type-variable/type-variable.md) | Defines a variable contract through a distinct Type identity |
| Capsule | [Type Capsule](../type-capsule/type-capsule.md) | Relates an owning Type to member contracts and Methods |
| Method | [Type Method](../type-method/type-method.md) | Defines callable behavior as an independently identified Type |
| Abstraction | [Type Abstraction](../type-abstraction/type-abstraction.md) | Defines a behavioral contract that other Types may satisfy |
| Scope | [Type Scope](../type-scope/type-scope.md) | Defines a semantic boundary for names and relations |

These are roles within the Type model, not a universal taxonomy of all concepts. Each role remains meaningful through its own contract and responsibility.

#### Why These Type Roles?

A role is justified when it represents an independent responsibility not already expressed by specialization, composition, or use of an existing role. The current roles are Variable Type, Capsule, Method, Abstraction, and Scope; their contracts explain why each responsibility remains distinct. A concept such as a Rule, Relation, Protocol, Workflow, or Policy may itself deserve Type identity, but that decision is separate from whether it deserves a new Type role.

#### Capsule — Type with Owned State

A Capsule is a Type role that relates an owning Type to member contracts and Methods. Its membership relation does not create a member identity or decide how a runtime instance stores it. [Type Capsule](../type-capsule/type-capsule.md) owns the membership contract and its boundaries.

#### Method — Type as Callable Behavior

A Method is an independently identified Type role for callable behavior. It has an owner and a callable contract; it is not merely an operation name attached to a data layout. [Type Method](../type-method/type-method.md) owns its receiver relation, signature roles, and the boundary between definition, call, and execution.

#### Abstraction — Type as Specification

An Abstraction is a Type role for a behavioral contract that other Types may satisfy. Its identity remains distinct from satisfying Types; satisfaction does not transfer behavior or merge identities. [Type Abstraction](../type-abstraction/type-abstraction.md) owns composition, satisfaction, and the conditions for behavioral substitution.

#### Scope — Type as Semantic Boundary

A Scope is an independently identified Type role that delimits a semantic boundary. Depending on its contract, that boundary may organize names, relations, ownership, or visibility. Scope does not mean only a local code block, and containment does not erase the Scope's identity. [Type Scope](../type-scope/type-scope.md) owns the role's semantic boundary.

#### Type roles and Type relations

Role membership alone does not establish a Type relation. Particular Type identities may be connected through explicit relations:

| Relation | From → To | Meaning owned by |
| --- | --- | --- |
| Inherits | Child Type → declared parent Type | Type Variable |
| Owns membership | Capsule → member contracts and Methods | Type Capsule and the member's domain |
| Attaches behavior | Method → receiver Type | Type Method |
| Composes requirements | Abstraction → included Abstraction | Type Abstraction |
| Satisfies | Type → Abstraction | Type Abstraction |

Inheritance preserves both the child and parent identities. Satisfaction is a separate judgment against an Abstraction contract. Ownership and composition also have their own semantics; none is implied by the mere fact that two Types occupy different roles.

A Capsule is not automatically a specialization of an Abstraction; an Abstraction is not a specialization of a Method; and a Method is not a specialization of a Scope. A particular Type relation may connect such concepts where its owner defines that relation, but there is no universal role hierarchy.

This graph-of-relations view is broader than the Type module. Modeling should state which semantic relation exists instead of relying on a role taxonomy to imply it.

### Type metadata

A Type has an identity and contract; associated policies and descriptions may be carried alongside that contract without silently changing the identity.

#### Authorization

Authorization determines whether a subject may perform an operation on a Type or member at a particular boundary. It is a policy over identified participants, Types, operations, and contexts. Capsule membership alone neither grants nor denies access, and the Type identity of a member can be relevant to a policy decision. The authorization contract owns the policy and enforcement relation; this Type model does not impose one universal public/private default.

A policy may be evaluated at more than one layer. A Type-level rule, a member relationship, and an operation boundary can all contribute where their contracts say so. The existence of a boundary does not make an authorization policy redundant, and a marker in a declaration is not itself enforcement.

#### Implementation intent

A Type may declare an intent that tooling can inspect before actual satisfaction is complete. This is useful while a Type is under construction: tooling can compare its available Methods with an intended Abstraction and help the author see missing work before conformance holds. Intent is a claim that can support scaffolding or review; it is not proof that the required Methods exist, a substitute for them, or evidence that the Type satisfies an Abstraction. [Type Implements](../type-implements/implements.md) owns this relation.

#### Human-facing identity

Names, summaries, overviews, localized descriptions, and user-facing labels help people understand a Type. They do not replace Type_Identifier and should not create an independent string-keyed identity system.

For example, one Method or concept may have a long name, a short form, or a localized display name. An interface may accept aliases or choose which spelling to suggest, but an alias alone does not create another Type identity. Separating human-facing text from the functional definition allows translation wording to change without changing the Type contract.

The shared descriptive surface is declared in [detail.kh](protocol/detail.kh). Localized and generated realizations should derive from one source of meaning; a translation update must not silently alter executable behavior. The metadata-carrier rule records the current repository policy for those artifacts.

#### Resource and complexity claims

A resource-growth guarantee and an estimate about one implementation are different claims. A Type contract may state a guarantee when users can rely on it; a measurement or estimate describes a realization. [Computational Complexity](../../computer/computational-complexity/complexity.md) owns the shared complexity contract.

### Type and Modeling

Type is not a substitute for modeling. Modeling identifies the concepts, concerns, boundaries, constraints, and relations that the system needs. Type gives an identified concept a stable identity and contract. It does not decide the system's decomposition by itself.

Modeling may identify an Abstraction as a contract and a Capsule as a realization that owns behavior and state. Creating one does not automatically create the other; their relation must be stated by the relevant Type contracts. If the ownership or relation of an implementation is unclear, the model and its contracts need clarification rather than relying on a language construct to guess.

An anonymous positional group does not earn Type identity merely by containing multiple values. It may be a temporary arrangement; when it represents an independently meaningful concept, or begins to carry validation, formatting, conversion, or other behavior, the model should decide whether it needs its own identity and contract. Leaving such behavior scattered around an anonymous data bag can produce the anemic-domain-model problem. This reason to name a concept applies when its meaning or responsibility is independent; it does not make every pair or throwaway grouping a new Capsule.

### Generics and Ownership Ambiguity

Reusability alone does not decide which domain owns a collection, its members, or the relations those members must preserve. A generic container can provide traversal or storage behavior; the domain contract states what its elements mean and which operations preserve their relationships.

For example, a collection of URI values and the number of encoded characters in one String are different concerns. The first describes membership in a domain collection; the second describes a particular value's representation or content. They should not be forced into one abstraction merely because both can be counted. A ConnectionList may use a Connection_Identifier to find a Connection; the collection contract must preserve that relation on insertion and retrieval, since a storage container's key and value types alone do not prove it. The domain that defines a particular collection owns its element meaning and membership rules; a generic container can provide traversal without claiming that meaning.

### The ownership graph

A Type that owns state defines how that state is used through its contract. Another Type does not gain the owner's behavior or policy merely by referring to or grouping it. A Capsule relation can group member contracts without transferring identity or operational responsibility.

This is separate from a memory layout or runtime reference graph. Grouping a member in a model does not by itself decide where bytes are stored, how a reference is represented, whether references alias, or how long a referent lives. Those decisions belong to Memory/Reference and runtime contracts.

### Explicit behavior ownership

Each Method definition has one owner. Inheritance can make the Method available through a child Type under the applicable lookup relation, but it does not copy the definition, change its original owner, or transfer ownership to every Type that can call it. [Type Method](../type-method/type-method.md) owns the detailed boundary between definition ownership, lookup, replacement, and execution.

A behavior-providing Type may be reused by explicit calls or relations. Reuse does not imply that behavior has been copied into each consumer.

### Structure is fixed by definition

A running system exercises structure established by its definition; an instance does not create a new Type identity or add a declared contract. Runtime selection among alternatives that are already defined is execution, not Type creation.

Three boundaries make this precise:

1. **Selection is execution:** selecting among already declared alternatives does not, by itself, add a new alternative to the model.
2. **Inputs are data:** a value that parameterizes defined behavior exercises the contract; it does not extend the set of declared Types.
3. **Platform services are consumed through contracts:** a deployed system may rely on infrastructure or other systems, but using an already declared interface is not acquisition of a new Type identity by the caller.

The Runtime and Compiler domains own the permitted execution mechanisms. If a running instance could establish new Type structure, identity and capability would become facts discovered in runtime data rather than parts of the definition. A new alternative therefore enters through a changed definition and its realization; choosing among alternatives already declared remains execution. This Type principle draws that boundary without prescribing how a release, deployment, or platform update is carried out.

### Type and rules

A Type contract may include rules about valid states, relations, or behavior. The concern constrained owns the meaning of the rule; a relational constraint should not be duplicated onto every Type it mentions.

These concerns are different:

- **An invariant** constrains every valid state of one Type, such as a nonnegative account balance.
- **A relational constraint** constrains multiple identified participants, such as a relation requiring that a referenced owner exists.
- **A behavioral rule** constrains a transition, such as which state changes are allowed.
- **A business policy** may vary by organization, context, or time. A discount limit, for example, may change when policy changes; it should not be treated as a permanent Type invariant merely because it affects instances of that Type.
- **An authored Rule** is a governed artifact that states or enforces a requirement; it is not automatically identical to a Type invariant.

The kind of concern and its owner determine whether a statement is a stable invariant, a relation constraint, a transition condition, or a changeable policy. Process Rule and Modeling own their respective Rule and constraint concepts. A Type document can identify the boundary without absorbing those domains' contracts.

### Concepts outlive their labels

A useful concept should not be discarded merely because its name is associated with a different programming tradition. Encapsulation, for example, can describe an access boundary whether or not a language calls its declarations objects, records, or Types. A Boolean contract also needs some way to preserve its valid value set, regardless of whether a design calls that boundary an object, a module, or a constructor rule. The Type model does not require one particular realization of that boundary.

Conversely, adopting a familiar label does not prove that the system has the same contract as another language. The model should ask what responsibility the concept performs and identify what replaces that responsibility if it is removed. The relevant Type role and Modeling contracts decide where it belongs; vocabulary alone does not.

### Type and relations

A Relation connects Types but is not automatically another Type role. It may deserve a Type when the domain gives the relation its own identity, rules, lifecycle, or behavior.

An employment relation between a Person and an Organization may need its own identity when it has a start date, end date, status, and rules that change independently of either endpoint. A simple pointer between two Types need not become a Type solely because it has two ends. The same modeling criteria used for any other concept apply.

## The Type module

The shared Type contract is declared in [type.kh](protocol/type.kh). It composes the Type identity observer, lifecycle observer, Type lifetimes, and human-facing Details. [Type_Identifier](protocol/identifier.kh) identifies the Type definition; the identifier observer exposes it. [Type_LifeCycle](protocol/life-cycle.kh) and [Type_LifeTimes](protocol/life-times.kh) describe the Type definition's support record, separately from runtime instance creation, initialization, and reclamation. The lifecycle observer is declared in [life-cycle.observers.kh](protocol/life-cycle.observers.kh); the current shared contract does not enumerate lifecycle states.

The Details contract in [detail.kh](protocol/detail.kh) exposes Name, Abbreviation, Aliases, Domain, Summary, Overview, UserActionNote, and DevActionNote. These answer different human-facing questions: what the Type is called, where it belongs, what it means, and what action is appropriate for an end user or integrator. They complement rather than replace the Type_Identifier.

A Type identifier, a runtime instance identity, a Variable or binding identity, and a reference to a referent answer different questions. Type_Identifier identifies the Type definition. [computer/types registry operation Types.GetByID](../../computer/types/protocol/types.kh) resolves a supplied Type_Identifier to a registered Type definition; it does not mint a Type identity, create an instance, or identify a Variable binding. The computer/types registry contract also offers lookup by general Identifier and registration; it is not an instance or reference registry.

The Type module owns [Computer_Types](protocol/types.kh), a read-only collection abstraction for Type definitions. It specializes `READONLY_Type` from the container module and exposes element access, membership, count, and iteration for Type values.

The separate [computer/types registry](../../computer/types/protocol/types.kh) owns registration and lookup of Type definitions. Its `Register`, `GetByID`, and `GetByIdentifier` operations address the catalog; [Type_Identifier](protocol/identifier.kh) identifies each Type definition. The Type-owned collection and registry therefore state separate operations over Type definitions: collection membership and catalog admission and retrieval.
