---
Title: "Modularity"
Start Date: "2026-08-15"
ID: 496333
---
# Modularity

## Abstract
Modularity is the organization of a System into independently meaningful Modules with explicit boundaries, responsibilities, and relationships. A Module is itself a System: it has a [Structure](../../../modules/knowledge/system/system.md#structure) — capabilities and constraints — may contain Concepts, Processes, Structures, and other Modules, and interacts with other Modules through explicit relationships rather than through uncontrolled knowledge of their internals.

Modularity is therefore not a property of source files, directories, packages, processes, servers, repositories, containers, or deployment units. Those may represent or host Modules, but none defines what a Module is. A system may be externally perceived as one integrated system while being internally composed of many independent Modules. Conversely, a system may be distributed across many processes or services while still being poorly modularized.

A Module should preserve a coherent responsibility and a stable identity while allowing independently evolving behavior to be attached where the model requires it. Optional Modules are one important form of this extensibility: they may enrich or constrain the behavior of a Module without becoming part of the latter's essential identity. Such Modules may be invoked through existing service requests and responses and, where appropriate, through event-target capabilities already present in the participating Types or Modules. These capabilities do not require introducing a new data model merely because the interaction is described as an Event.

The identity a Module carries is also what makes a collision between two names a finding rather than a nuisance. Where one term has to stand for two different things, two independently identified Responsibilities have been collapsed onto one identity, and what is owed in answer is a boundary each can be named within and an explicit relationship between them — never a second name for one of them, and composition where one is wanted only as a means of reaching the other.

## Introduction

### Motivation
The term *module* is used throughout architecture, programming languages, organizational design, and systems engineering, but its common technical usage is often tied to a particular implementation mechanism. A module may be identified with a package, a directory, a library, a project, a service, a container, or another deployment artifact. These representations are useful, but treating any one of them as the definition of a Module makes the model dependent on the current technology.

Memar requires a more stable concept because Modules appear across many of its other concepts. Modeling needs to determine when behavior belongs to an independently modeled unit rather than being absorbed into another Concept. Protocols need to describe how Modules can interact. Khayyam needs a language-level representation of modularity without allowing file layout, package management, or distribution mechanisms to define the concept itself. Process needs to distinguish behavioral progression from structural boundaries.

The absence of a dedicated definition also causes related ideas such as Rules, Plugins, Events, Packages, Services, and Microservices to be treated as if they were interchangeable with Modules. They are not. A Module is a structural concept; other terms may describe a relationship, capability, mechanism, representation, or deployment arrangement.

This document therefore establishes the conceptual meaning of Modularity and the boundary between Module and the mechanisms commonly used to represent or extend one.

### Methodology
The definition begins from System rather than from programming-language constructs. A Module is examined as a System with a bounded responsibility and explicit relationships to other Systems. Its properties are derived from what such a boundary must accomplish rather than from the terminology or conventions of a particular software ecosystem.

The discussion deliberately distinguishes:

- Concept from representation;
- Module from deployment unit;
- Module from Type;
- Module from Protocol;
- Module from Rule or other domain-specific mechanisms;
- Event as a capability and interaction pattern from Event as a separate data model;
- essential structure from optional extension.

Examples are used to expose distinctions, not to prescribe a universal domain model. A domain example must therefore not be read as asserting that the named concepts or relationships are mandatory in every implementation.

## Explanation

### Module as a System
A Module is a System that provides a coherent structural boundary around capabilities or responsibilities.

Because a Module is a System, the definition of System applies to it. A Module can therefore have its own Concepts, Structures, Processes, Models, Protocols, and relationships. It may itself contain other Modules. Its boundary is meaningful because it determines what belongs to the responsibility of that Module and what is related to it from outside.

The word *module* does not imply a particular physical size. A Module may be represented by a small amount of implementation or by a substantial body of implementation. Size is not the criterion; coherent responsibility and meaningful independence are.

A Module also does not imply isolation. A useful Module is normally part of a larger System and therefore participates in relationships with other Modules. Independence means that the Module retains its own identity and responsibility across those relationships, not that it must operate as a closed system.

#### Module and System
A Module is a System considered under a modular boundary.

This does not mean that every System is automatically a Module. Calling a System a Module asserts an architectural role: the System is being treated as a bounded part of a larger System whose responsibility can remain meaningful independently of the surrounding parts.

The same concrete System can be considered at different levels. A complete organization may be considered as one System, while its accounting capability, sales capability, or other bounded responsibility may be considered as Modules within that System. The choice must follow the relationships and responsibilities being modeled rather than the physical deployment structure.

### Module Identity and Responsibility
A Module is not defined by the list of features currently requested by its consumers.

Its identity comes from its Responsibility — in the sense defined at [System → Responsibility](../../../modules/knowledge/system/system.md#system): its Purpose expressed relative to the larger System that contains it — and the capabilities and constraints it exposes and enforces. New behavior should therefore be added to a Module only when that behavior belongs to the Responsibility that gives the Module its identity.

This distinction is essential for long-lived systems. A stable Module should not continuously change its internal model merely because a new organization, consumer, policy, or contextual variation asks for a different behavior. If the new behavior represents an independent Responsibility, it should be modeled independently and related to the original Module.

This does not imply that every variation must become a separate Module. Creating boundaries has a cost. Whether a variation has enough independent meaning, Responsibility, lifecycle, or evolution to justify its own boundary is not something a Module boundary can settle by being declared — see [System → When Is a Responsibility Coherent?](../../../modules/knowledge/system/system.md#when-is-a-responsibility-coherent) for what can actually be checked, and [Process → Modeling and Observation Form a Cycle](../../process/process.md#modeling-and-observation-form-a-cycle-not-two-separated-phases) for why this is typically discovered by proposing a boundary and then observing whether it holds, rather than decided correctly in one step. `modeling.md`'s own [Domain Decomposition over Aggregate-Root Modeling](../../../modules/knowledge/modeling/modeling.md#domain-decomposition-over-aggregate-root-modeling) walks through exactly this cycle for a `username` field originally modeled inside `User`.

No modularity property is established by modeling alone. What can be checked is whether a part has an independent behavioral boundary and lifecycle, and it is checked by proposing the boundary and observing whether it holds; coherence, coupling, and whether a boundary was needed at all are judgments stated against a concern, and a tool that measures one of them supplies evidence for that judgment rather than a verdict.

Strong module boundaries introduce explicit relationships and therefore require discipline. They can also introduce indirection where a small, stable variation could have been implemented directly. Separating optional behavior into independent Modules can increase the number of concepts that must be understood. If the boundary is invented only to satisfy a pattern, the result can be more complicated than the original design.

Modularity can therefore fail in two opposite directions:

- insufficient separation, where unrelated responsibilities become entangled;
- excessive separation, where trivial responsibilities are fragmented into unnecessary boundaries.

The goal is not to maximize the number of Modules. The goal is to discover boundaries that correspond to real responsibilities and meaningful independence.

A capability also does not inherit identity from the concepts it operates on. A Module that reads, validates, constrains, or analyzes Concepts defined elsewhere does not thereby become part of those Concepts' own Modules, nor do those Concepts become part of the capability's identity. The boundary follows the Responsibility, not the endpoints a capability happens to touch.

#### One Term, One Identity
Within one System, a term that has to stand for two different things is not an ambiguity the model may carry. It records that two independently identified things have been collapsed onto one identity, and the collapse happened where they were brought together rather than where either of them was identified — each was already known by that term before they met. The name is not what is at fault, and neither remedy the vocabulary offers repairs it. A second name for one of the two restores the ability to say which is which while leaving the collapse exactly where it was, and it leaves behind a permanent reminder that the identity was never settled. Letting one of the two answer to the other's term throughout is worse: it gives the collapsed identity an owner and leaves the two Responsibilities indistinguishable everywhere they meet.

A collision is therefore a finding about decomposition, and what it calls for is what any wrong boundary calls for here. Each of the two is identified by the Responsibility it actually carries — as two Responsibilities if they are two, and as one if only one of them was ever real, in which case the finding is that a boundary was invented where none was needed. Where both are real, they are related explicitly, so that the relationship between them is a modeled fact rather than a coincidence of vocabulary. Where one is wanted only as a means of reaching the other, that is composition: the part that wants it holds what it needs inside a boundary of its own and asks the owning part for what it does, instead of borrowing the other's term for the whole of it. This is [Capability Completeness](#capability-completeness) and [Module Identity and Responsibility](#module-identity-and-responsibility) applied to a case where the evidence of the fault is a word rather than an edit.

How a project then enforces what it has found is that project's own governance and not this document's subject. A project's naming rules are such governance, and where one of them asks how a declaration carries the identity of the part that owns it, and what a tool reports when it meets a collision, the mechanical half lives there — this document states only what the collision is and what is owed in answer to it.

#### Type and Module
Type and Module may both use abstraction and encapsulation, but they answer different questions.

A Type defines a kind of thing and the structure or behavior associated with that kind. A Module defines a bounded unit of responsibility within a larger System.

A Module may contain Types, and a Type may participate in the representation of a Module. Neither relationship makes the two concepts interchangeable. Encapsulation and abstraction are general principles that may apply to both; they are not evidence that Type and Module have the same identity.

### Core Structure and Optional Modules
Not every Module has the same role in a particular System.

Some Modules participate in the structure that the System's purpose depends upon. Removing one of them may mean that the resulting System no longer represents the same intended System. Other Modules are optional: removing them may change valuable behavior while leaving the essential purpose and identity of the larger System intact.

This distinction is relative to the System and its purpose. A Module is not inherently mandatory or optional in isolation.

An Optional Module is therefore a Module whose presence is not required for the essential structure of a particular System, while its presence may add, refine, constrain, or otherwise affect the behavior of that System or of another Module. Two Modules may be related explicitly and independently while differing in exactly this respect, so the distinguishing property lies with the containing System rather than with either Module or the relationship between them: one is required for the essential structure that System's purpose depends upon, and the other may be removed while that purpose and identity remain.

The distinction should not be confused with physical optionality in a package manager or configuration file. An implementation may make a component technically mandatory even when the conceptual Module is optional, or technically optional even when the conceptual Module is structurally essential.

#### Example: Pricing and Invoice Behavior
Consider a system that records the sale of a Product and produces an Invoice.

Pricing behavior may belong to a Module associated with the Product. The price of a service need not be a fixed value. A transportation service, for example, may have pricing behavior that depends on location, time, route, demand, or other conditions. These may be represented by independently evolving Modules without changing the identity of the Product itself.

An Invoice may then have its own optional Modules that affect the amount payable at the Invoice level. A discount applied to an Invoice does not imply that the underlying Product's price became zero. The Product's pricing and the Invoice's final amount are different concerns at different levels of the model.

This distinction prevents an extension at one level from being incorrectly modeled as a modification of a concept at another level.

### Pluggable Behavior
A Module may expose relationships through which independently modeled Modules can attach behavior to it.

The purpose of such a boundary is not to predict every future extension. It is to allow a stable Module to remain stable while new behavior can be modeled independently when that behavior does not belong to the Module's essential responsibility.

This is the general principle behind the modeling rule that extensible behavior belongs to pluggable Modules. A discount mechanism, for example, need not cause the Invoice model to acquire a new field or branch for every possible discount policy. The Invoice can expose an appropriate relationship, while the independently modeled Module carries its own Concepts, rules, and behavior.

The same principle can apply outside software. A legal system may have a stable constitutional structure while later laws add behavior within the authority permitted by that structure. An organization may have stable institutional responsibilities while optional policies or programs extend how those responsibilities are carried out. The analogy does not make these domains identical; it illustrates the same structural distinction between a stable boundary and independently evolving additions.

#### Pluggable Does Not Mean Plugin
*Pluggable Module* describes an architectural relationship, not necessarily a plugin mechanism.

A Module may be pluggable even when its implementation is compiled into the same artifact, stored in the same repository, or deployed together with the Module to which it relates. Conversely, a dynamically loaded plugin is not necessarily a well-designed Module merely because it can be loaded dynamically.

The architectural question is whether the added behavior has an independent conceptual boundary and can attach through an explicit relationship. The loading, linking, packaging, or deployment mechanism is a separate concern. How this repository places a pluggable Module, and how it tells one from a foundational Module and from a composition, is Classification (`modules/knowledge/modularity/placements.md`).

### Foundational Concepts Should Remain Few
When a new requirement arrives, the traditional reflex is to ask which domain it belongs to — and, finding none, to create one. Memar's expectation is the opposite: the set of genuinely independent foundational Concepts in a mature System tends to be small and stable, and most apparent variety is carried by capabilities that attach to those few foundations through explicit relationships, Optional Modules, and Rules.

The industry ecosystem offers a large inventory of recognized domain names, and each can look like evidence that a corresponding foundational Concept must exist. It is not: an industry taxonomy describes how today's products happen to be packaged, and adopting it as a decomposition plan reproduces that packaging inside the model. The first hypothesis for an apparently new domain should therefore be that it names a capability — a relationship, Rule, or independently evolving Module — over Concepts that already exist. Only when the requirement demonstrably cannot be expressed that way does a candidate foundational Concept earn examination through the ordinary test: an independent Responsibility, behavioral boundary, or lifecycle (see [System → When Is a Responsibility Coherent?](../../../modules/knowledge/system/system.md#when-is-a-responsibility-coherent)).

Two failure directions guard this principle. Collapsing a genuinely independent concern into an existing Concept because "foundations should stay few" is under-modeling; promoting every recognizable domain name into a foundational Concept is artificial decomposition. Both are already treated as opposite failures in [Modeling → Concept Existence vs. Model Existence](../../../modules/knowledge/modeling/modeling.md#concept-existence-vs-model-existence); what this document adds is the prior expectation about which direction real Systems usually err in: toward proliferation of foundations, not scarcity.

Applied mechanically, the preference for few foundations becomes a reason to refuse legitimately independent Concepts, forcing them into awkward relationships with unrelated hosts until the distortion is expensive to undo. The heuristic shifts the burden of proof; it cannot replace the judgment it serves.

### What Earns Foundational Status
The expectation that foundational Concepts remain few still needs a way to decide, for a specific candidate, whether it belongs to that small set or to the capabilities layered above it. Importance is not the test: a concern can dominate an organization's daily work and still be fully expressible through existing foundations, while a quietly load-bearing abstraction may be irreplaceable.

The working test is this: attempt to express, through the remaining abstractions, the part of reality the candidate currently covers. If the result forces the fabrication of a new foundational abstraction, or a distortion of an existing one, the candidate has earned consideration for foundational status. If the gap can instead be filled by an independently modeled capability attaching to existing Concepts — a relationship, Rule, or Optional Module — the candidate belongs above the foundations, regardless of how central it feels to any particular organization.

Two guards keep the test honest. First, the fabrication must land inside the foundational set: difficulty, inconvenience, or verbosity in modeling without the candidate is not evidence; only pressure to invent or bend another foundational Concept counts. Second, the test runs against requirements that actually exist, not anticipated ones — a candidate does not become foundational because some imagined future requirement might someday lack a comfortable home (see [Foundational Concepts Should Remain Few](#foundational-concepts-should-remain-few)).

The test is asymmetric by design. Removing a foundational Concept degrades the expressive power of the remaining foundations themselves; removing a non-foundational one merely removes one capability among many that the same foundations continue to carry.

"Fabrication" and "distortion" remain qualitative judgments, and borderline candidates — those sitting between specialization and foundation — can be argued either way by motivated reasoning. The test narrows and disciplines the debate; it does not replace the judgment at its center.

### Rules as a Provisional Term
The general concept of Rule — what it is, who introduces it, where executable Rules live (`rules/` beside `protocol/`), and how Rule relates to linters and rule engines — is defined in [Rule](../../process/rule/rule.md). This section states only the **modular** consequence.

In the modularity model, a Rule is a Module developed on its own, related to another Module. Its distinguishing characteristic is not that it contains an `if` statement or that it is processed by a rule engine. It is that the behavior it represents can be attached to an existing Module without becoming part of that Module's essential identity.

The same concept is seen through the graph lens as a first-class node connected by an edge to the structure it governs (see [Separating Structure (Code) from Policy (Rule)](../../../modules/knowledge/modeling/modeling.md#separating-structure-code-from-policy-rule)). [Rule → One Concept, Two Lenses](../../process/rule/rule.md#one-concept-two-lenses) states that the two are one concept rather than two, that neither lens is primary, and what each lens owes a Rule that claims it; this section states only the modular consequence.

#### Scope Matters
An extension can act at different levels without becoming the same behavior.

For example:

- a pricing Module can determine the price of a Product or service;
- an Invoice-level Module can alter the amount payable on an Invoice;
- another Module may validate whether a proposed service can be included in an Invoice;
- another may prevent a status transition when a condition is not satisfied.

These behaviors may all be optional Modules, but they do not become one concern merely because they can affect a final outcome. Their boundaries are determined by the Module to which their responsibility relates.

This distinction is particularly important for financial and commercial models. A field such as `discount` on an Invoice may incorrectly collapse a potentially independent family of behaviors into one representation. A model should instead preserve the distinctions that actually exist in the domain.

### Capability Completeness
A Module that introduces a relationship with independent domain meaning owns the complete capability that makes that relationship meaningful: the relationship itself, the rules governing when it may exist and what it implies, and any processing required to realize its effects. Splitting one capability across several Modules — its data recorded by one endpoint's Module, its processing implemented by another, its rules held by a third — divides a single Responsibility across boundaries none of which can evolve or be replaced on its own.

Completeness is the negative test accompanying identity-based boundaries: if removing a capability requires coordinated edits to several otherwise-unrelated Modules, its boundary was drawn incorrectly. This does not forbid a capability from *using* other Modules' services; it forbids the capability's own semantics and behavior from having more than one owning Module. Where the endpoints of a relationship belong to different Modules, its owning Module is the one whose Responsibility it serves: an endpoint, where its boundary already spans every case the relationship covers, and otherwise neither endpoint, since the relationship is then a Responsibility of its own — the test [Modeling → A Relation Several Domains Need Is Defined Once](../../../modules/knowledge/modeling/modeling.md#a-relation-several-domains-need-is-defined-once) states for domains. Equally, completeness is not a license to absorb the endpoints' internals — the owning Module must not take over validation, state, or decisions that belong to the Concepts it relates; it owns what makes the relationship work, nothing more.

Completeness pulls against minimality: honoring it tends to produce Modules larger than a bare relationship definition, and "completeness" can be misused to justify swallowing neighboring responsibilities wholesale. The test remains whether the added material varies for reasons tied to this capability's own Responsibility, not whether it could physically be placed here.

### Event as a Module Capability
An Event is not necessarily a new data model introduced solely to notify other Modules.

A Type or Module may choose to expose an EventTarget capability. EventTarget indicates that other participants may be able to subscribe to a defined occurrence involving that Type or Module, according to the applicable contract.

The capability belongs to the Type or Module that exposes it. It does not require creating a separate conceptual model for every event.

This preserves the distinction between:

- the thing whose occurrence is relevant;
- the service request or response that carries the relevant data;
- and the communication pattern through which interested participants are informed.

Existing service request and response models can therefore be sufficient for event-related interaction when the domain does not require another distinct concept. The fact that a request is delivered because an event occurred does not, by itself, justify introducing an Event DTO or another parallel data structure.

#### Example: Validating an Invoice Transition
Suppose an Invoice is about to change status and the Invoice exposes an appropriate event-target capability around that transition.

An Optional Module responsible for transportation constraints may receive the relevant request or notification and determine that the selected transportation service cannot be used for the goods in the Invoice. The Module can report the violation before the transition is finalized, preventing the Invoice from reaching the invalid state.

The Invoice model does not need to acquire a new field or branch for every organization-specific transportation rule. The Optional Module remains independently modeled and can be replaced, extended, or omitted according to the System's requirements.

The example does not prescribe a particular event broker, queue, callback mechanism, or programming construct. Those are implementation mechanisms whose suitability depends on the actual Process and System constraints.

### Module, Process, and Protocol
Module, Process, and Protocol describe different dimensions: a Module provides a structural boundary for capabilities or responsibilities; a Process describes progression, interaction, and change; a Protocol describes declarative rules that govern one or more Processes within a System — see [Protocol](../protocol/protocol.md#what-is-a-protocol) for the full chain (System contains Processes, governed by Protocols). None of these should be substituted for another merely because a particular implementation represents them using the same programming construct.

The Module-specific consequence is this document's own to state: a Module boundary is not automatically a Process boundary, and a Process is not automatically bounded by any single Module — the same Process may cross several Modules, and the same Module may contain or participate in many Processes. [Process → Process and Boundary](../../process/process.md#process-and-boundary) and [Process → Process Composition](../../process/process.md#process-composition) give the fuller, Process-side treatment of why an implementation boundary (module, function, service, deployment unit) must not be assumed to coincide with a Process boundary; this document does not restate that reasoning, only the corresponding claim from Module's own side.

### Conceptual Relationships Are Not Runtime Coupling
A dependency recorded between two Modules at the conceptual level does not necessarily imply invocation-level coupling at run time. A relationship registered in the model may be realized asymmetrically: each side may act upon it at different times, through different mechanisms, or a third party may execute the relationship's effects without either endpoint invoking the other. Mutual conceptual dependence between two Modules is therefore not, by itself, a defect to be engineered away.

Forcing the dependency graph of the model to mirror the import restrictions of a particular language or runtime confuses representation with concept. Language-level cycle restrictions belong to the language layer — each language's own modularity document records them; they constrain how a model is expressed, not which relationships the domain admits.

### Module Among Related Concepts
Module shares tools such as abstraction and encapsulation with several other Memar concepts, which is precisely why its boundary needs to be stated plainly rather than left to be inferred. The table below is a quick-reference summary of distinctions already made in this document and in the documents of the other concepts named; it does not introduce new definitions, does not establish a hierarchy among the rows, and is not a substitute for reading each concept's own document.

| Concept | What It Defines |
| --- | --- |
| Abstraction | The degree to which internal detail is exposed or hidden |
| Encapsulation | The boundary of access to a System's internal state and behavior |
| Type | A kind of thing and the structure or behavior associated with that kind |
| Structure | The capabilities and constraints a System exposes and enforces |
| Responsibility | A part's Purpose expressed relative to the larger System containing it |
| Protocol | Declarative rules that govern one or more Processes within a System |
| Process | Progression, interaction, and change over time |
| Rule | Behavior attachable to a Module without becoming part of its essential identity; see [Rule](../../process/rule/rule.md) |
| Module | A System considered as a bounded part of a larger System, identified by its Responsibility |

This document does not yet place Module relative to every System-level concept in Memar — Framework in particular is not addressed here even though it was raised as a candidate for the same level as Module during the discussion that led to this document. That omission is intentional rather than an oversight; see Open Questions in the paired handoff.

### Modularity Is Not Deployment
A Module is independent of the mechanism used to deploy it.

A Module may be:

- represented by one file or many files;
- stored in one repository or several;
- compiled into one artifact or several;
- executed in one process or several;
- deployed together with other Modules or independently;
- represented by a library, package, service, or another implementation artifact.

None of these arrangements defines the Module.

Deployment is a representation and operational concern. Modularity is a conceptual and structural concern.

This distinction is especially important when evaluating architectural descriptions that use deployment boundaries as if they were modular boundaries.

### The Observer's Boundary and the Monolith Misconception
A System may appear integrated or indivisible from one observation boundary while being highly modular from another.

The word *monolithic* is frequently used as if it were the opposite of *modular*. That comparison is misleading when the terms refer to different dimensions.

A system observed from outside a particular boundary is necessarily encountered as one System at that boundary. Its internal modularity is visible only when the observer considers its internal structure.

Consequently, a single deployed artifact can contain many well-defined Modules. Conversely, many independently deployed services can collectively form a system whose internal responsibilities are tightly coupled and difficult to evolve independently.

The relevant architectural distinction is therefore not:

```text
Monolith  vs.  Microservices
```

but whether the system has meaningful modular boundaries and whether those boundaries preserve coherent responsibilities and manageable relationships.

A so-called monolithic implementation can be modular. A distributed implementation can be a Big Ball of Mud.

### Big Ball of Mud and Modularity
The Big Ball of Mud problem is better understood as architectural degradation than as a synonym for monolithic deployment.

A system becomes difficult to evolve when its boundaries and relationships lose meaningful structure: responsibilities become entangled, dependencies become uncontrolled, local changes propagate unpredictably, and the cost of understanding the system increases.

Changing the number of deployment units does not by itself repair this condition.

Splitting an entangled system into many services can preserve the same conceptual problem while adding network boundaries, operational complexity, and failure modes. Conversely, retaining one deployment unit does not prevent a system from having strong internal modularity.

The classic discussion of Big Ball of Mud is therefore relevant to this document as prior art about architectural erosion, not as evidence that a particular deployment style is inherently modular or non-modular.

### OOP, SOA, and Microservices
The history of software architecture contains repeated attempts to express modularity through increasingly visible boundaries.

Object-oriented programming made objects and classes prominent boundaries. Service-oriented architecture made services prominent boundaries. Microservices made independently deployable services prominent boundaries.

These approaches can provide useful mechanisms, but none of the names by itself defines modularity.

A common failure is to move the boundary outward without first establishing the conceptual boundary inward:

```text
Class boundary
    ↓
Service boundary
    ↓
Deployment boundary
```

If the underlying responsibilities and relationships remain poorly modeled, the new boundary can merely relocate the same coupling.

Microservices are therefore not the definition or culmination of modularity. They are one possible implementation and deployment arrangement for some systems.

Likewise, a monolithic deployment is not evidence that modularity is absent.

The important question is always whether the conceptual Modules have coherent responsibilities, explicit relationships, controlled knowledge of one another, and sufficient independence to evolve without unnecessary propagation of change.

### Event, Rule, and Mechanism-First Design
Modularity does not require a proliferation of specialized mechanisms for every relationship.

A common implementation tendency is to introduce separate abstractions for every communication pattern:

```text
Request
Response
Event
Command
Notification
Message
```

The existence of these names does not establish that all of them represent distinct concepts in the domain.

If an existing service request or response already expresses the required information, creating another model solely because the interaction is asynchronous or event-triggered can duplicate the model rather than clarify it.

Likewise, introducing a Rule Engine merely because a behavior has been called a Rule reverses the preferred direction of reasoning.

The correct direction is:

```text
Conceptual responsibility
        ↓
Required relationship or capability
        ↓
Process and interaction requirements
        ↓
Required properties
        ↓
Possible mechanisms
        ↓
Implementation
```

A mechanism is justified by a property that the System actually requires, not by the popularity of the mechanism's name.

### Modularity and Implementation Representation
The conceptual Module should not be forced to become a first-class programming-language construct merely because it is architecturally important.

A language may represent a Module using files, directories, namespaces, packages, capsules, types, or other constructs. A framework may represent it through manifests or dependency metadata. A deployment system may represent it through processes or services.

These representations are implementations of modularity, not its definition.

Khayyam's modularity treatment therefore belongs to the language and ecosystem layer. It should explain how the language expresses and resolves modular relationships without redefining the architectural concept of Module through filesystem or package conventions. The language's own modularity document records that language- and ecosystem-specific application.

### Placement in a Repository
The placements this repository gives a module — [Kernel](./labels/kernel.md) under `modules/`, [Pluggable](./labels/pluggable.md) under `modules-plugable/`, [Bundle](./labels/bundle.md) under `bundles/` — are these principles applied to a repository: a module the foundations cannot lose is kernel, one that is optional for a system is pluggable, and what only composes modules is a bundle. [Placements](./placements.md) states the tests, [Guest](./labels/guest.md) the label for a surface whose authority lies outside the project, and [Modularity Rules](./rules/README.md) what a placement is checked against.

### Protocol home
The Module concept's Khayyam surface lives in this module's [`protocol/`](./protocol/module.kh): `Module`, `Module_Identifier`, `ModuleModel`, module-to-module `DependOn`, the services a module contributes, and the `Computer_Modules` registry. Optional enrichments that would pull in pluggable domains (for example GUI pages) are not declared on the kernel type; they attach under [`modules-plugable/knowledge/modularity`](../../../modules-plugable/knowledge/modularity/modularity.md).

There is one Module owner. A second tree under `modules/computer/module` is refused: that path was storage and runtime residue mistaken for a second concept.

### Role folders are labels
A role folder inside a module (`protocol/`, `rules/`, `services/`, …) is a [folder label](../label/rules/folder-label/folder-label.md#the-rule): contents placed there take the role's word as a label. It is not the definition of Module. Which role words a composition uses is an organizational choice held by the pluggable [module-skeleton](../../../modules-plugable/knowledge/module-skeleton/README.md), not by this kernel document ([Kernel Neutrality](./rules/kernel-neutrality/kernel-neutrality.md#the-rule)).

### Content membership (owed)
How a content is added to or removed from a Module, and whether a Module holds its first content by an edge of its own, is this module's subject ([Content → Open decisions on proposals](../content/content.md#open-decisions-on-proposals) item 2). The relation is not a path and is not invented here as a filesystem walk. Until it is declared, governance that needs membership (for example method-attachment ownership) states the principle and does not pretend a directory check is the test.

### Dependencies between modules and projects
Module-to-module dependence is Module's (`DependOn` on the kernel type). How a **project** built with Memar pins dependencies on other repositories is also this domain's position, absorbed from the former `computer/module/dependency` document:

**The version-control repository is the dependency mechanism.** Dependencies are references into other repositories, pinned the way the VCS itself pins state, addressed as local relative paths within the project. A separate package-manager layer (central registries, remote import paths, transitive resolution algorithms, manifest-lockfile pairs) is a mechanism Memar's default does not require.

Consequences in brief:
- A clone is self-describing from repository history plus declared references — no registry required for reproducibility.
- A dependency's internal dependency graph is that dependency's encapsulation; the consumer pins what it uses and does not reconcile transitive conflicts as if they were its own.
- Semantic versioning remains available as producer communication; it is not enforced by a package-manager mechanism this model removes.
- Large trees remain a cost; VCS-level sharing (a local clone cache) is the expected mitigation. Submodule sharp edges are accepted as the price of an honest pin in history.

What this does not claim: that downloading needs no care; that submodules are ergonomic; that vendoring or monorepo one-version policies are forbidden — they are alternative answers to the same reproducibility need.
