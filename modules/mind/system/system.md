---
Title: "System"
Start Date: 2026-07-14
ID: 495570
---
# System

## Abstract
This document establishes explicit, foundational definitions for the core concepts that all other Memar documents depend on: **System** and related word such as **Architecture**, **Technology**, **Knowledge**, **Model**, **Abstraction**, **Protocol**, **Framework**, and **Implementation**. These terms are widely used across disciplines, yet their meanings are often inconsistent, context-dependent, and sometimes contradictory. Within a single conversation, two participants may use the word "system" to refer to entirely different categories of entity, or the word "protocol" to mean anything from a network handshake to an entire organizational constitution. Misunderstandings at this level propagate upward and create ambiguity throughout the entire development process.

Memar therefore defines these foundational concepts explicitly and precisely before introducing higher-level architectural guidance. This document does not claim to invent new meanings for these words; rather, it selects, from the space of existing usage, definitions that are scientifically grounded, maximally general, and internally consistent with one another and with the Terminology document's principles. The goal is not to override other communities' usage, but to ensure that within the Memar ecosystem, every reader and contributor shares the same understanding of what these words mean.

This document is deliberately positioned before all other conceptual documents. The Terminology document establishes *why* precise terminology matters and *how* to evaluate it; this document establishes *what* the key terms actually mean. All subsequent documents that use these concepts — Modeling, Protocol, Capsule, Widget, and any future document — should depend on this document, not the reverse.

## Introduction

### Motivation
The immediate motivation for this document emerged from a concrete, observed problem: during the drafting of earlier Memar documents, the same term was repeatedly interpreted differently by different contributors, and sometimes differently by the same contributor at different points in the discussion. Specifically:

- **System** was assumed to be one kind of entity by one contributor and a different kind by another.
- **Architecture** was assumed to concern only high-level design decisions by some, and to span the entire development lifecycle by others.
- **Protocol** was assumed to be a communication contract by some, and a broader conceptual umbrella by others.
- **Technology** was assumed by many readers to mean tools, software, or physical devices — a narrow interpretation that excludes methods, processes, organizational practices, social mechanisms, and cognitive techniques, all of which are technologies by any complete definition.

Each of these misunderstandings, in isolation, is minor. In aggregate, they produce a conceptual foundation that is unstable: reasoning built on ambiguous terms produces ambiguous results, and the ambiguity compounds as higher-level concepts are defined in terms of lower-level ones.

The deeper motivation is structural. Memar's Terminology document establishes that terminology shapes mental models, and that mental models shape architecture. If the most fundamental terms in Memar's conceptual foundation — System, Architecture, Technology — are left undefined, every document that uses them implicitly imports whatever interpretation each reader happens to carry. This is the same mechanism the Terminology document describes under "conceptual leakage": a general concept (System) becomes understood only through its most familiar exemplar (a software system), and the broader meaning is lost. The result is that architectural reasoning becomes unconsciously constrained by whatever subset of each concept's meaning is most locally familiar, rather than by the concept's full scope.

A foundational document that defines these terms explicitly is therefore not a philosophical luxury. It is a structural prerequisite for the coherence of every document that follows. The purpose of these definitions is not merely semantic consistency — it is to improve the quality of mental models used to reason about systems. Terminology debt, as the Terminology document argues, is a root cause of architectural debt: imprecise terms produce imprecise mental models, and imprecise mental models produce imprecise architectures. This document intervenes at the earliest possible point in that chain.

### Methodology
The definitions in this document are synthesized from multiple sources — systems theory (von Bertalanffy, Boulding, Checkland), philosophy of technology (Ellul, Mumford, Heidegger), philosophy of science (Popper, Kuhn, Lakatos), and software architecture (ISO/IEC 42010, IEEE 610.12) — with explicit attention to internal consistency and to the Terminology document's principles of concept-first thinking, terminological precision, and scientific methodology. No single existing standard provides a complete, mutually consistent set of definitions for all the concepts Memar needs; synthesizing from multiple sources produces a more useful result than uncritically adopting any one of them.

## Explanation

### Why This document Exists
Every Memar document that discusses how to build, model, or reason about software systems uses words like "system," "architecture," and "technology." These words are so common that their meaning feels obvious — until two contributors discover they have been using the same word to mean different things. This document prevents that discovery from happening late and expensively, by establishing clear, agreed-upon definitions at the earliest possible point.

The definitions in this document are not arbitrary. They are selected to satisfy three constraints simultaneously:

1. **Scientific grounding.** Each definition is grounded in established academic or philosophical traditions where such traditions exist, and is stated with enough precision to survive criticism. This is consistent with the Terminology document's preference for Scientific-layer terminology as the foundation for architectural reasoning.

2. **Maximal generality.** Each definition is broad enough to encompass the full range of entities the term is used to describe across disciplines — physical systems, conceptual systems, social systems, computational systems, and organizational systems — without becoming so vague that it ceases to be useful. Protocol's particular scope and constraints are owned by [Protocol → What Is a Protocol?](../../knowledge/protocol/protocol.md#what-is-a-protocol).

3. **Internal consistency.** The definitions are mutually consistent: System is defined independently of its implementation, and Architecture is defined in terms of System; Technology is defined as applied knowledge directed at systems, not as artifacts; and the relationships between all concepts form a coherent graph rather than a collection of independent assertions.

### How to Read This document
The main explanations state what this document's concepts mean and how they relate to System; they are intended to give a reader substantive understanding before a Rule is needed. A link to a Rule supplies the executable checks for a decision, not a substitute for reading the concept's explanation. A Task timeline preserves the questions, evidence, and decisions that led to a revision; it is not the current definition of a concept.
### A Note on Systems Thinking
Systems thinking applies broadly because a person, team, company, programming language, habit, or conversation can be examined through the relationships among its elements and the boundary an observer draws. The broad use of a System lens is not the same claim as a formal System classification: the formal criteria preserve the term's ability to distinguish. [System-Hood Claims](rules/system-hood-claims/system-hood-claims.md) carries the complete conditions for making that distinction.

### System
A **System** is a bounded collection of interacting elements considered through the relations and behavior that organize them as a whole. Whether a purpose, goal, function, or intention is assigned to or selected by that System is a separate claim, not a universal precondition for calling it a System.

The elements of a system may be physical, conceptual, organizational, social, cognitive, or computational. A system is not defined by what it is made of, but by the existence of relationships between its elements that produce coherent behavior.

A family, a government, a software application, a legal process, a scientific theory, a transportation network, a market, a language, a biological organism, and an organizational culture may all be considered systems. The defining characteristic is not the material substrate but the relational structure: elements that interact in ways that produce behavior the individual elements alone would not produce.

This definition is deliberately general. It is drawn from and consistent with the systems theory tradition (von Bertalanffy, 1968; Boulding, 1956; Checkland, 1981), which treats systemhood as a property of relational organization rather than of material composition. A System, in this view, is examined by asking what elements and relations are included, what boundary distinguishes the subject from its environment, and what behavior or properties arise from their organization.

Systemhood classifies an examined subject under an explicit boundary; it is not inherited by a concept's name. A particular ongoing architectural practice may be studied as a System, while a short architecture note does not qualify just because it records a design decision. A framework description may constrain several Systems without itself being their System, while a specific, evolving framework community may qualify under its own boundary. A Model or Process is likewise not automatically a System or automatically excluded from being one: its instance and relations determine whether the criteria apply. This keeps System as a useful analytical classification rather than a second definition for every related concept. [System-Hood Claims](rules/system-hood-claims/system-hood-claims.md) supplies the procedure for making that classification.

#### System Properties and Classifications
**Goal direction and purpose.** Systems theories do not treat goal direction, function, and purpose as one interchangeable property, and they do not supply one universal goal requirement shared by every account of System. Keeping them distinct matters because an observer's account of what a System does can otherwise be mistaken for an intention held by the System. Ackoff's classifications and von Bertalanffy's treatment of finality inform this distinction without establishing a universal criterion for Systemhood ([Ackoff, “Towards a System of Systems Concepts,” 1971](https://doi.org/10.1287/mnsc.17.11.661); [von Bertalanffy, *General System Theory*, “Types of Finality”](https://uranos.ch/research/references/VonBertalanffy1968/Von_Bertalanffy_Ludwig_General_System_Theory_1968.pdf#page=47)).

**Boundary.** A system has a boundary that distinguishes its internal elements from its external environment. The boundary is not necessarily a physical barrier; it is the point at which the criteria for system membership change. In a software system, the boundary may be defined by a deployment unit, a module, or an API surface. In an organizational system, the boundary may be defined by membership, role, or contractual relationship. The boundary is an analytical choice made by the observer, not an inherent property of the system's material — the same collection of elements may be analyzed as one system or as multiple overlapping systems depending on where the observer places the boundary.

Where an organization develops its own model of a System, that level is its own Boundary; two organizations' models of the same elements may therefore constitute two Systems, each internally consistent and neither a mis-drawn version of the other.

**Emergence.** A system exhibits behavior that emerges from the interaction of its elements but is not reducible to the properties of any individual element. This is a core insight of systems theory and is what distinguishes a system from a mere collection. A pile of sand is a collection; a sand dune — which has shape, stability properties, and responses to wind that no individual grain possesses — is a system.

**Interdependence.** The elements of a system are interdependent: a change in one element may propagate to others through the relationships that connect them. This interdependence is what makes systems both powerful (coordinated behavior) and fragile (cascading failure).

**Responsibility.** When a System is considered as a part of a larger System, its Responsibility is the contribution or obligation attributed to it relative to the larger System's stated concern. This is a relationship to a containing System, not proof that the part or whole has an intrinsically chosen purpose. A part with no containing System has no Responsibility in this relative sense.

#### When Is a Responsibility Coherent?
A Responsibility is not established by declaration. Asserting that a part "has a coherent responsibility" makes no claim that can be checked, in the same way that asserting a module "has high cohesion" makes no claim that can be checked unless it also says cohesive *for whom*, and *with respect to what future change*. What can be checked is narrower: whether the part has an independent behavioral boundary and lifecycle — whether it can change, be replaced, extended, or reasoned about without requiring an unrelated part to change with it for reasons unrelated to the part's role in the stated concern.

Responsibility coherence matters because a Responsibility statement relates a part's contribution to its containing System's concern, while whether that part's boundary is independent can only be established through observation. The boundary and the evidence for it may change as the model is revised. Apply [Responsibility Coherence](rules/responsibility-coherence/responsibility-coherence.md) when making or reviewing that claim. See [Process → Observation](../../process/process.md#observation) for the general relationship between an observed property and the thing being observed.

#### What a System Is Not
A system is not its implementation. The same system — understood as a bounded collection of interacting elements whose organization is considered as a whole — may be implemented in radically different ways. A government may be implemented as a democracy, a monarchy, or a technocracy without ceasing to be a system for governing. A financial system may be implemented with physical currency, digital ledgers, or barter without ceasing to be a system for facilitating exchange. Confusing a system with its implementation is a specific instance of the concept-vs-representation confusion that the Terminology document identifies as a primary source of architectural error.

A system is not a product. A product is one possible implementation of one possible system. The product "Microsoft Excel" is not the system "spreadsheet-based computation and data organization." The former is an artifact; the latter is a functional abstraction that could be realized by any number of products, past, present, or future.

A system is not a technology. A technology is knowledge applied to develop systems. The system is the entity that results from, or is modified by, the application of that knowledge. Confusing these two categories leads to reasoning of the form "we need a new system" when what is actually needed is new knowledge about how to modify the existing system — a distinction that matters because the solution path is different in each case.

### Structure
**Structure** is the set of capabilities and limitations (constraints) a System exposes and enforces.

Capabilities are what the System *can* do — the operations, transitions, and interactions available to those who interact with it. Constraints are what the System *cannot* do, or the conditions under which a capability is available, valid, or forbidden. Structure, in this sense, defines the space of admissible operations for a System: what is permitted, what is forbidden, and under what conditions a given capability applies.

#### Structure Is Not the Arrangement of Parts
Structure is not the arrangement of a system's parts — its component hierarchy, module layout, or dependency graph. That is a separate concern: how a system is composed or assembled. Much of the confusion around the word "structure" in general usage traces back to the construction industry, where "structure" and "building" are used almost interchangeably to mean the physical arrangement of a construction — walls, beams, floors. That usage describes composition, not capability and constraint, and Memar does not inherit it.

The arrangement of a system's parts is distinct from its Structure. A component layout may be one input that determines a System's Structure — how parts are arranged can affect what the System can and cannot do — but the layout itself is not the Structure. Confusing the two treats a description of parts as though it were a description of capability and constraint, the same kind of concept-vs-representation confusion identified in the Terminology document.

#### The Inseparability of Capability and Constraint
Capabilities and constraints are two aspects of the same Structure, not independent properties that happen to coexist. A constraint such as no shared mutable state forbids one kind of interaction while enabling thread safety; a central kitchen removes private cooking while enabling economy of scale, quality control, and operational efficiency. A structural proposal therefore changes both what a System can do and the conditions or limits under which it can do it. The complete requirements for examining both sides of a change are in [Structure Change Evaluation](rules/structure-change-evaluation/structure-change-evaluation.md).
#### Structure, Behavior, and Implementation
Structure cannot be understood as static shape alone: a description of fields or storage layout does not state the capabilities and constraints a System exposes and enforces. The behavioral and implementation checks for this distinction are in [Structure Change Evaluation](rules/structure-change-evaluation/structure-change-evaluation.md).
### Process
A System boundary identifies the subject whose organization is being examined; a Process describes activity and change that may occur within, cross, or be observed in relation to that boundary. Observing a Process can reveal which capabilities a System actually exposes, which constraints it enforces, and where observed behavior diverges from its stated Structure. Naming a Process is not a precondition for the System to exist, and a Process does not become part of one fixed System merely because one observer studies it there. The [Process document](../../process/process.md#process-and-system) owns the meaning of Process and its full relation to System; this section explains why a System boundary does not determine the identity or scope of every Process.

#### Process and Structure
Structure and Process describe a System from different vantage points: Structure defines the space of admissible operations; Process describes how activities, interactions, and changes progress within that space. A System can expose a capability that is never invoked. A Process that attempts an operation its System's Structure forbids is a failure, a violation, or evidence that the Structure was mis-specified. Repeated observation of Process can reveal a mismatch between stated and enforced bounds. The rule for examining such observations while evaluating Structure is in [Structure Change Evaluation](rules/structure-change-evaluation/structure-change-evaluation.md); Process's own treatment is in [Process](../../process/process.md).
### Architecture
**Architecture** is the collection of processes involved in the design and development of a system.

Architecture spans the development and evolution of a System because decisions made at different times can shape its Structure, behavior, and long-term properties. This is deliberately broader than the common shorthand that limits architecture to high-level decisions from an early design phase. The criterion for classifying a decision and the examples that show why phase is not decisive are in [Architecture Qualification](rules/architecture-qualification/architecture-qualification.md).

#### What Architecture Is Not
Architecture is not a phase. It is not something that happens before implementation and then stops. The architectural consequences of a decision are determined by the decision's impact on the system, not by when the decision was made. A decision about how to handle concurrent writes to a database, made during implementation, is architectural if it affects the system's consistency guarantees, performance characteristics, or failure modes — which it almost certainly does. Treating architecture as a phase encourages the false belief that architectural thinking can be "completed" before implementation begins.

Architecture is not a document. An architecture document describes architectural decisions; it is not the decisions themselves. Confusing the description with the thing described leads to a situation where the document is maintained but the actual system has drifted away from it — a common and well-documented problem in large-scale software development.

Architecture is not the structure of a system. The structure of a system is one output of architectural processes. But those processes extend beyond producing structure: they involve the reasoning by which constraints were evaluated and some accepted while others were rejected, the decisions about what to model and at what level of abstraction, and the principles that will guide future evolution. Structure without this processual context is a snapshot that cannot be reasoned about or adapted; it can only be copied or replaced.

#### The Relationship Between Architecture and System
Architecture does not exist independently of the system it addresses. There is no such thing as "architecture in general" — only architecture *of* a particular system, *for* a particular purpose, *under* a particular set of constraints. This is why System is defined before Architecture in this document, and why the two concepts could not meaningfully be separated into independent documents: every statement about architecture is implicitly a statement about the system being architected, and every statement about how to understand a system is implicitly an architectural statement about what aspects of the system matter.

Architectural knowledge can transfer between Systems, but its usefulness depends on the target System's purpose, constraints, and context. [Architecture Qualification](rules/architecture-qualification/architecture-qualification.md) carries the requirements for evaluating that applicability.

#### Shape Is Not Control, and Not One-Way
Throughout this document, Architecture is described as "shaping" a System. This word is chosen deliberately — it captures the active, transformative role architecture plays in determining what a system becomes. But "shapes" does not mean "controls," and it does not mean the influence is one-way.

Consider an ongoing architectural practice in a community that uses a classical style: its conventions permit certain choices (grand columns, ornate detailing, specific proportions) and make other choices (minimalist blank walls, uniform white surfaces) less admissible. A particular practice of this kind can be examined as a System when its own boundary and interactions meet the System criteria; the name of the style alone does not establish that classification. In doing so, it shapes what the resulting building can express — grandeur, authority, permanence. But it also creates constraints: high cost, specialized labor, long construction timelines. A decision-maker who encounters these constraints during the architectural process may revise their original goals, which in turn re-invokes the goal-selection process and reshapes the architecture itself. The influence is bidirectional and iterative: the architectural process affects the emerging building, while experience with the constraints of realization affects the architecture.

The same bidirectionality holds in software. An architecture that mandates a specific consistency model shapes every subsequent design decision — but the experience of implementing that consistency model may reveal that it is too expensive for the system's actual workload, which feeds back into architectural revision. Architecture shapes the System; the System, through its behavior under real conditions, reshapes Architecture. This is not a defect of the definition — it is how real development works, and the definition is designed to accommodate it rather than to pretend it does not happen.

#### An Instruction Set Architecture as a Boundary Specification
An Instruction Set Architecture (ISA) specifies the operations, state, and externally visible behavior that software may rely on from a processor. It defines a hardware-software boundary without dictating the processor's internal circuits; different processor implementations can satisfy the same ISA while differing in performance, physical design, and cost. This makes an ISA a useful example of consequential architectural decisions, but the specification itself is not the collection of processes by which Architecture is defined in this document. The ISA specification records decisions made through those processes.

The decisions recorded in an ISA include which operations exist, how memory and registers are addressed, what state software can observe, and how defined exceptional conditions behave. Those choices constrain compatible implementations and software, while the implementation's physical substrate, manufacturing limits, workloads, and toolchains expose trade-offs that may motivate later revisions or extensions. The history of x86, Arm, and RISC-V illustrates distinct design and evolution paths; it does not mean that every ISA family is one System or that Architecture is a static document. [IEEE's instruction-set overview](https://technav.ieee.org/topic/instruction-sets/) describes the ISA as the behavior visible to software while leaving internal circuit realization open; Arm likewise describes ISA as part of a computer's abstract model ([Arm ISA glossary](https://www.arm.com/glossary/isa)).
#### A Working Test: Does This Deserve to Be Called Architecture?
The design choices recorded in an Instruction Set Architecture specification provide a calibration point for system-level impact: their consequences emerge through the interaction of software expectations, processor implementations, operating conditions, and constraints beyond any one instruction. The criteria for deciding whether a candidate merits the name Architecture, including the scale and System properties that make the test useful, are in [Architecture Qualification](rules/architecture-qualification/architecture-qualification.md).
#### Architectural Weight as a Spectrum
The broad definition of Architecture could make every development decision architectural in a trivial sense. Architectural weight retains the distinction by relating attention to the decision's impact while keeping the evaluation standard equally strict at every weight. The complete criterion is in [Architectural Weight](rules/architectural-weight/architectural-weight.md).

### Technology
**Technology** is the knowledge used to create, modify, operate, or evolve systems in pursuit of specific goals.

Technology is not limited to tools, machines, or software. Methods, processes, skills, organizational practices, social mechanisms, communication techniques, governance structures, and cognitive strategies may all be technologies. A technology may be physical, conceptual, organizational, or cognitive.

Technology should therefore be understood as applied knowledge rather than as a collection of artifacts. The artifact — the phone, the database, the building — is a product of technology, not technology itself. The technology is the knowledge that made the artifact possible: the understanding of materials, the engineering methods, the design processes, the organizational coordination, and the accumulated practical experience that together enable the artifact's creation and operation.

This definition is consistent with the Technology Terms layer in the Terminology document, which defines technology as "the application of knowledge — techniques, skills, methods, and processes — to develop systems, whether those systems are tools, artifacts, or bodies of engineering knowledge, in order to achieve a specific goal." It extends that definition by making explicit that the systems technology develops are not limited to physical or computational artifacts. A legal system, a governance process, a method of scientific peer review, a classroom pedagogy, and a cultural norm of polite disagreement are all systems, and the knowledge used to create, maintain, or evolve them is technology.

#### The Scope of Technology
The broader usage of Technology beyond devices, software, and industrial processes is established in philosophy of technology and the academic study of technological systems. Ellul (*The Technological Society*, 1964) treats technology as a totality of methods applied in human activity. Mumford (*Technics and Civilization*, 1934) distinguishes techniques and methods from the artifacts they produce. Both accounts focus on how things are done — the knowledge, methods, and processes — rather than only on what results. The practical requirements for examining technology as applied knowledge across physical, social, organizational, and cognitive Systems are in [Technology Analysis](rules/technology-analysis/technology-analysis.md).
#### Technology vs. Artifact
The distinction between technology and artifact is one of the most consequential conceptual distinctions in this document, because confusing the two leads directly to Tool-First Thinking — the anti-pattern identified in the Terminology document where reasoning begins from a familiar tool rather than from the underlying problem.

When technology is understood as artifacts, the reasoning chain becomes:

```
Artifact → What it does → Problem it solves
```

When technology is understood as knowledge, the reasoning chain becomes:

```
Problem → What kind of system would address it → What knowledge is needed → Which artifacts embody that knowledge
```

The second chain is the Concept-First sequence that the Terminology document advocates. The first chain produces architectures that are shaped by the capabilities and limitations of whatever artifacts the reasoner happens to be familiar with, rather than by the actual structure of the problem.

### Knowledge and Science
System claims depend on what is currently known about the subject and its environment. Scientific practices make those claims open to observation, testing, criticism, revision, and correction; they do not turn a provisional account into certainty. The [Knowledge document](../../knowledge/knowledge.md) owns the meaning of Knowledge and its relation to Data, Information, and Document.

**Science** is the methodology — the set of practices, norms, and institutions — by which knowledge is produced, tested, revised, and accumulated. Science is not a body of facts; it is a process. What is currently accepted as knowledge is a provisional outcome of that continuing process.

Within Memar, the relationship between science, knowledge, and technology follows a directional influence:

Science produces knowledge. Knowledge, when applied toward specific goals, becomes technology. Technology is applied through system development, where systems are shaped by both framework (which defines the design space) and architecture (which defines the concrete realization). This directional influence is what the Terminology document's Concept-First Thinking establishes, and it is the reason that Memar prefers scientific terminology as the foundation for architectural reasoning: the closer a term is to the scientific end of this influence chain, the more likely it is to have been subjected to explicit definition, falsifiability, criticism, and revision — the mechanisms that produce reliable knowledge. This direction is an epistemic priority, not an irreversible production pipeline: observed system behavior, a failed realization, or a new constraint can send inquiry back toward revised knowledge, technology, framework assumptions, or architectural decisions. The implementation and architecture sections describe those feedback relations where they arise.

#### The Role of Science in Memar
Memar does not claim that science is always correct. It claims that science is currently the strongest known methodology for constructing reliable knowledge — a pragmatic claim, not an ideological one, as the Terminology document states. Scientific knowledge evolves. Models are replaced. Theories are revised. What distinguishes science from other knowledge-production methods is not that it is immune to error, but that it has built-in mechanisms for detecting and correcting error: reproducibility, peer review, falsifiability, and cumulative revision.

Memar's practical use of this scientific foundation, including the examples of graph theory, constraint satisfaction, and thermodynamics, is specified in [Scientific Treatment Before Technology](rules/scientific-treatment-before-technology/scientific-treatment-before-technology.md).

### Model
The System concept and a Model's subject are not coextensive. A System can exist without anyone modeling it, and modeling can have a subject that is not a System. When a Model represents a System, that relation records a selected account of the System for a purpose; it neither creates the System nor exhausts what the System is. The [Modeling document](../modeling/modeling.md) owns the meaning and scope of Model and Modeling, including the reasons a representation selects some claims and omits others.
### Abstraction
An **abstraction** is a simplified representation of a selected aspect of reality that preserves information relevant to a particular purpose while deliberately omitting information that is not.

Abstraction is the primary mechanism by which complexity is managed in system design. Without abstraction, every system design decision would need to account for the full complexity of the underlying reality — every electronic circuit would need to account for quantum electrodynamics, every software module would need to account for processor microarchitecture, every organizational design would need to account for individual psychology. Abstraction allows reasoning to proceed at the level of detail that is appropriate to the decision being made.

Abstractions are not inherent properties of reality. They are constructs created by observers for specific purposes. A useful abstraction for one purpose may be useless or misleading for another. The abstraction "temperature" is useful for designing a heating system but useless for designing a chemical reaction — the latter requires knowledge of molecular kinetic energy, which temperature abstracts away. The same principle applies in software: the abstraction "user" is useful for designing an authentication system but may be misleading for designing a recommendation engine, where the relevant entity is closer to "a sequence of observed preferences over time" than to "a person with an identity."

#### Abstraction and Leaky Boundaries
An abstraction omits information without making that information cease to exist. Database abstractions may hide concurrency, network abstractions may hide latency and failure, and organizational abstractions may hide communication patterns; each can fail when its omissions become relevant. The rationale and complete practice for selecting abstractions whose leakage can be understood are in [Abstraction Leakage](rules/abstraction-leakage/abstraction-leakage.md).
#### Structural Abstraction vs. Purposive Abstraction
The examples above — temperature, user — describe **purposive abstraction**: a deliberate choice, made for a specific reasoning goal, about what to preserve and what to discard. But not all abstraction is chosen. A second, more fundamental kind of abstraction is imposed on any observing System by its own Structure, before any purpose is even considered.

Every System that observes another System is itself a System, with its own capabilities and limitations. What it can perceive of the observed System is bounded by those limitations, whether or not it intends to abstract anything at all. A human eye responds to a narrow band of electromagnetic wavelengths and is structurally incapable of registering the rest; this is not a simplification chosen for a purpose, the way an engineer chooses to reason about "temperature" instead of molecular kinetic energy — it is a constraint of the observing System's own Structure, present before any purpose is chosen. Purposive abstraction operates on top of, and is bounded by, this prior structural abstraction: a reasoner can choose to discard information it structurally had access to, but it cannot choose to include information its own Structure never made available in the first place.

One practical consequence follows directly: what any System knows of another System is never the observed System directly, but the observing System's best available reconstruction of it, shaped by the observer's own Structure. This is consistent with, and reinforces, the fallibilist position already established in the Knowledge and Science section — that scientific knowledge does not claim certainty, only mechanisms for detecting and correcting error. Those mechanisms are necessary precisely because no observing System has unmediated access to another System; every account of a System is itself the output of some other System's abstraction process, structural and purposive together, and is therefore always provisional and open to revision as the observing System's own capabilities change.

### Protocol
A Protocol may govern one or more Processes within a System, and the System's boundary gives that Protocol a context. Protocol, Process, and System are related concepts, but the existence of a Protocol is not a precondition for a System to exist. The Protocol domain owns the definition of Protocol and its governance relation to Process; see [Protocol → Protocol, Process, and System](../../knowledge/protocol/protocol.md#protocol-process-and-system).
### Framework
A **framework** is a description of a system.

Here, **description** carries its ordinary sense: **a statement that represents something in words** (or, more broadly, in any symbolic form). This document does not treat Description as a specialized technical term requiring its own dedicated topic — it is used in the same sense the word carries in general usage, and the discriminative work in this document is done by what is being described (a system) and how (see Model, above, for the closest related concept, and Framework and Model, below, for how the two differ despite both being kinds of description).

A framework does not describe a particular realized system. It defines a space within which multiple systems may be created, understood, or evaluated. Framework descriptions characteristically exist prior to, and independently from, any specific realization of the system they describe — a property this document terms *hypothetical* (meaning "assumed before realization," not "imaginary or unrealizable").

Framework and Architecture are co-equal aspects of a System — neither is "above" or "below" the other. They answer different questions: Framework defines *what kinds of solutions are allowed*; Architecture defines *which solution was chosen*. The relation between a Framework's design-space constraints and a System's Architecture is explained in the [Framework section](#framework); the section also distinguishes the description that defines a design space from the realized System constrained by it.

#### Framework as Aspect, and Framework Considered as a System
A framework's core identity, as used in this document, is that of a description — not a System. This distinction matters because it is easy to slide from "a framework constrains a system" into treating "being a System" as part of what a framework fundamentally is. It is not — in the same way that Technology's core identity is applied knowledge, not System (see Technology, above). System is never baked into a concept's core definition in this document; at most, it is a secondary lens that may or may not apply to a given instance of a concept, and Framework is no exception to that rule.

**Framework Considered as a System.** Independently of the aspect relationship above, a specific framework may, in a given instance, also be examined as a System in its own right. Khayyam, considered as an evolving body of documents, contributors, and conventions, can be studied this way — it has its own Architecture, its own contributors, its own emergent design outcomes — quite apart from any System built using it. But this is a fact about Khayyam specifically (and about any sufficiently mature, evolving, multi-contributor framework), not a claim built into what the word "Framework" means. A framework does not need to be a System, or to be studied as one, for the Framework-as-Aspect relationship above to hold: even a small, single-author, never-revised framework still constrains the Structure of systems built within it. Whether a particular evolving framework community also qualifies as a System depends on its own elements, boundary, interactions, and emergent behavior; that status is not part of the definition of Framework.

**Framework as Aspect.** When a System S is built within a framework F, F's description functions as an aspect of S — specifically, the part of S's Structure that S inherited from F rather than chose for itself. This is what "Framework and Architecture are co-equal aspects of a System" means: S's Structure is partly shaped by decisions made within S (Architecture) and partly shaped by constraints inherited from F (Framework-as-aspect). What enters S from F is a share of S's Structure — the capabilities and constraints S inherited from F rather than chose for itself — and an aspect of a description is not a part placed inside the System that description describes: F stays outside S, and what S receives is the share of Structure F's description accounts for (see the [Framework section](#framework)).
This mirrors the pattern already established for Architecture: the concept's definition does not require System-hood, but a sufficiently rich, ongoing instance of the concept may be modeled as a System when that lens is useful for reasoning about it. The relationship is also not one-to-one: a single framework can be an aspect of many different Systems simultaneously (Khayyam is an aspect of the Structure of every system built with it) while, from its own vantage point and only when the System lens is applied to it, remaining one System.

### Implementation
An **implementation** is a concrete realization of a system's design, expressed in specific technologies, languages, and tools.

An implementation is the point at which abstract architectural decisions become executable artifacts: source code, configuration files, infrastructure definitions, deployment scripts, and the other artifacts that, taken together, constitute a runnable or operable system.

Implementation can feed experience back into Modeling, Architecture, and Technology, so a sequence of conceptual understanding, technology selection, and realization is an epistemic priority rather than a linear pipeline. Reversing the sequence can make incidental implementation characteristics shape the resulting Architecture. The broader Concept-First sequence is stated in [Terminology → Concept-First Thinking](../terminology/terminology.md#concept-first-thinking).

#### Implementation Is Not Architecture
A common source of confusion in software development is the belief that architecture becomes visible only in implementation — that the architecture "is" the code. This is a conflation of two genuinely different things: the design decisions that shape the system (architecture) and the concrete artifacts that express those decisions (implementation). The same architectural decisions can produce different implementations in different languages, on different platforms, or under different constraints. The architecture is what remains constant across these variations; the implementation is what changes.

The distinction matters because the same architectural decisions can produce different implementations, while some changes to a System's structure, behavior, or properties have consequences that ripple across implementation. The complete criteria for classifying a decision by its System-level impact, including examples such as variable-name changes, function refactoring, query optimization, module boundaries, communication patterns, and data models, are in [Architecture Qualification](rules/architecture-qualification/architecture-qualification.md).

Emphasizing the distinction between architecture and implementation can create a perceived separation between "architects" and "developers" that may not be healthy for a project. Memar does not endorse this separation. Every contributor who makes decisions that affect the system's structure or behavior is, to that extent, engaging in architectural activity, regardless of their title. The distinction between architecture and implementation is a distinction between kinds of decisions, not between kinds of people.

### Ecosystem
An **ecosystem** is a System whose constituents are themselves Systems that interact through relationships within a shared environment the ecosystem comprises, while the Structure of the whole — its capabilities and constraints — is fixed by no design, single or collective, and emerges from those interactions.

Structure is used here in exactly the sense defined above: the capabilities and constraints a System exposes and enforces. The definition's claim concerns the *origin* of a whole-level Structure, not a second meaning of the word. Where a System's whole-level capabilities and constraints are laid down by a definition its constituents are built to satisfy — a product's source of truth, a corporation's governing design, a consortium's charter — that System is not an ecosystem, however Systems-like its constituents are. In an ecosystem nobody holds the whole's definition: its capabilities and constraints arise from the constituents' interactions and remain under no party's authorship.

**Constituents are Systems, not parts.** The constituents of an ecosystem are Systems in their own right — each can be examined within its own boundary and relations. Some constituents may have goals or purposes, but these do not thereby become the purpose of the whole ecosystem. Designed artifacts qualify as constituents: a tool's Structure is fixed by *its own* definition, which is compatible with the whole's Structure remaining emergent. What the definition excludes is a whole whose Structure any definition fixes.

**The environment is inside the boundary.** Consistent with the scientific sense the word carries in ecology — organisms and their physical environment treated as one unit — the shared environment the interactions depend on is part of the ecosystem, not a backdrop outside it. Boundary placement remains an analytical choice (see System > System Properties and Classifications > Boundary), so the same territory may be analyzed as several overlapping ecosystems.

**A center is not a designer.** An ecosystem typically has a center of gravity — a framework, a technology, a place — that orients its interactions without governing the whole. Deliberate ecosystem-building exists — designing the environment, seeding constituents, setting incentives — but designing the environment is not designing the whole: the interactions that produce the whole's Structure remain the constituents'. The Memar ecosystem is the standing instance: the framework's documents are its center of gravity and constrain every System built within them, while which implementations exist, which organizations participate, and what tooling emerges are nobody's design — they are the ecosystem's emergent Structure.

**Distinctions.** An ecosystem is not a **Framework**: a framework is a description defining a design space; an ecosystem is an entity, and a framework may sit at its center as a constituent. It is not a **community**: a community is an ecosystem's participant-side, while the ecosystem also comprises the artifacts, conventions, and environment those participants interact through. It is not a **platform**: a platform is a substrate constituent, not the whole formed around it. It is not a **market**: a market is an ecosystem viewed through its exchange relationships — a legitimate narrower term, not a rival one.

**Colloquial usage.** Industry usage swings between the structural sense defined here and a marketing sense — "join our ecosystem" — in which a single vendor designs and governs the whole, which by this definition is precisely not an ecosystem. The marketing sense is a Business Term ([Terminology → Business Terms](../terminology/terminology.md#business-terms), which already lists ecosystem movements among its examples) and carries no weight in Memar documents; where it is meant, the concrete relationships are named instead.

The definition follows the Terminology document's requirements for authority over a term ([Terminology → Terminology Authority and Governance](../terminology/terminology.md#terminology-authority-and-governance)): the boundary above, its distinctions from related terms, the colloquial usage acknowledged, and the rationale — Memar's documents need one precise collective noun both for the external practice-world whose defaults they examine ("the software ecosystem's conventions") and for the Memar ecosystem formed around the framework; left undefined, the word lets the marketing sense ride in with the structural one.

### Relationships Between Concepts
The concepts defined in this document are not independent, but their relationships cannot be captured by a linear ordering, a tree, or a taxonomy. They form a conceptual graph — a network of nodes (concepts) connected by different types of edges (relationships). This section makes those edge types explicit, because in a graph, ambiguity lives not in the nodes but in the edges: if the types of relationships between concepts are not clearly distinguished, readers will fill in the gaps with assumptions — often hierarchical ones — that the document does not intend.

#### Systemhood Is About an Examined Instance, Not a Concept Name
A concept's name or abstract definition does not settle whether a particular instance meets the System criteria. The classification applies to a subject examined under a stated boundary; it is not inherited by every artifact, activity, or description that instantiates a related concept. A formal System claim still requires interacting elements, a boundary, behavior or properties arising from their organization, and interdependence ([System-Hood Claims](rules/system-hood-claims/system-hood-claims.md)).

Architecture is defined here as processes involved in a System's design and development. An ongoing architectural practice may itself be examined as a System when its contributors, decisions, tools, and feedback have an identifiable boundary and produce interdependent outcomes. A short design note does not become a System by recording an architectural decision. The Instruction Set Architecture example below is a specification that records consequential design decisions; it is not itself the process that produced them.

A Framework's identity as a description and its effect on systems built within its design space are independent of whether a particular framework community also qualifies as a System. Khayyam, considered as an evolving body of documents, contributors, conventions, and decisions, can be examined under such a boundary; this instance-specific view does not make Systemhood part of the definition of Framework. The Protocol domain owns claims about whether a particular Protocol instance qualifies as a System.

A Model, Process, or Structure is likewise neither automatically a System nor categorically excluded from being one by its name. A Model may represent a subject that is not a System, and a Process may cross the boundary selected for a System; either may also be examined as a System in its own right if the instance independently meets the criteria. These distinctions keep classification of an instance separate from the meaning of the concept used to describe it.
#### A Conceptual Map
The diagram gives examples of relation claims that may connect a System to its environment, descriptions, activities, and realizations. It does not assert that every System has every relation shown: each edge applies only when its source, target, scope, and direction fit the subject being modeled. A Model may instead represent another subject, and a Protocol governs only Processes within its stated scope.

```
Framework description --constrains design space for--> System
Architecture processes --shape--> System
System behavior --informs and can revise--> Architecture processes
System --exposes and enforces--> Structure
Process --may occur within or cross boundary of--> System
Protocol --governs scoped--> Process
Model --may represent for a purpose--> System or a selected aspect
Implementation --realizes a particular design of--> System
```

The Framework description shown in the diagram remains outside the System boundary; the edge represents how its constraints shape the possible Structure of a System built within it. The resulting Structure is within the System, while the description that constrained it remains external. A particular evolving framework community may also qualify as a System under its own boundary, as discussed in [Framework as Aspect, and Framework Considered as a System](#framework-as-aspect-and-framework-considered-as-a-system); that is a distinct relation and instance-specific classification.

#### Edge Types: What Kinds of Relationships Exist?
The diagram above uses distinct relationship labels rather than a single "depends on" arrow. This is deliberate. The relationships between these concepts are not all of the same kind, and treating them as if they were — as a single "dependency" type — is what produces the hierarchical misunderstandings this document seeks to prevent. The primary edge types are:

**contains**: A System contains Processes and Structures. A city contains streets; a body contains metabolic processes. This is a structural/compositional relationship — the part exists within the whole and contributes to its behavior.

**described by**: A System can be described through its Structure or its Processes. This is not the same as containing them. A city *contains* streets, and it can also be *described by* those streets. Both statements are true, but they express different relationships: one is about composition, the other is about epistemic access.

**shaped by**: Architecture shapes a System, while experience with that System may continuously reshape the Architecture. This is an active, transformative relationship — Architecture participates in determining what the System becomes — and the influence may be bidirectional. An ongoing architectural practice may itself qualify as a System only when the particular practice satisfies the System criteria; the existence of this relation does not classify Architecture in general as a System. This relationship's direction does not, by itself, classify either System's exchange with its environment.

**constrained by**: A Framework constrains the design space of Systems built within it. A framework is a description of a system; the `constrained_by` relationship captures the effect of that description on another System's Structure. The constraint is not necessarily documented or explicit — an implicit framework element (e.g., Linux's "everything is a file" principle) can constrain a System's Structure just as effectively as a formally specified one.

**expressed by**: Processes can express a System. This relationship is about manifestation: processes make aspects of a System's Structure and purpose observable over time when such processes are present in the subject and relevant to the model.

**represented by**: A Model may represent a System or an aspect of it. Representation is an epistemic relationship: for a stated purpose, the Model stands in for the System with respect to the aspects it preserves. A Model may instead represent another subject in reality.

**governed by**: Protocols govern Processes within a System. Governance is a regulatory relationship: the protocol defines what interactions are valid, in what order, and under what conditions.

**realized by**: An Implementation realizes a System's design as concrete artifacts. Realization is the relationship between abstract design and executable form.

**influences**: A general-purpose relationship that captures mutual effects between concepts. Architecture and Process continuously influence one another. Implementation experience influences Modeling. Technology influences Architecture.

**produces**: Science produces Knowledge. This is a generative relationship — one concept is the output of another's activity.

**enables**: Technology enables System Development. Knowledge enables Technology. This is a capability relationship — one concept makes another possible without fully determining it.

These edge types are first-class concepts in the conceptual graph — the relationships between nodes carry as much meaning as the nodes themselves. Distinguishing their kinds matters because the same two concepts may be composed, described, governed, represented, or influenced in different ways; collapsing those meanings into a single generic dependency would hide the claim the edge makes.

#### Epistemic Influence vs. Structural Containment
A critical distinction pervades the graph above, and failing to recognize it is the primary reason readers mistakenly place Architecture "above" other concepts:

- **Epistemic influence** is directional and non-symmetric. Science produces knowledge (not the reverse). Technology enables system development (not the reverse). These are directional influences that reflect the order in which concepts should be understood for sound reasoning — the Concept-First sequence.

- **Structural containment** is about what is part of what. A System contains Processes. A System contains Structures. These are not hierarchical rankings among concepts; they are statements about how the concepts compose.

- **Perspective relationships** are about how we access or interact with a concept. A System can be described by its Structure, represented by a Model, or realized by an Implementation. These do not compete; they coexist. The represented-by relation is one possible use of a Model and does not make every Model a representation of a System.

The error of reading Architecture as an "uber-concept" comes from conflating these relationship types — specifically, from interpreting "Architecture shapes a System" as "Architecture contains or is above Structure, Process, and Model." It does neither. Architecture shapes a System. Structure describes a System. Process may express a System. A Model may represent a System, but can also have another subject. These are different edge types, not a hierarchy.

#### Cross-Cutting Concepts
Several concepts do not occupy a single position in the graph but operate across the entire conceptual structure:

- **Abstraction** is not a stage; it is a mechanism used at every point in the graph. Scientists abstract reality into models, architects abstract systems into structures, and implementers abstract details into interfaces. Abstraction is the cognitive tool by which complexity is managed at every level.

- **Model** may represent a System or another subject, and Modeling is an activity that can accompany many stages of system development. Its subject, purpose, and relation to a System are owned by [Modeling](../modeling/modeling.md).

- **Process** is not subordinate to Architecture. Architecture and Process continuously influence one another — architecture shapes processes, and processes in turn reveal, validate, and reshape architecture. Process pervades the entire graph: systems contain processes, architecture governs processes, technology enables processes, and implementation realizes processes.

#### Co-Equal Aspects of System
**Framework and Architecture** are co-equal aspects of System, not in a parent/child hierarchy. They are related but distinct: Framework defines *what is possible*; Architecture defines *what was chosen*. A framework is a description of a system that defines a design space; architecture applies processes to realize a particular system within that space. Both produce constraints, but of different kinds (domain-level vs. system-level). See the Framework and Model sections above for the distinction between a framework that defines a design space and a model that represents a subject.

#### System as Central Node
The relationships this document examines include Architecture *of* a System, a Framework providing a design space *for* systems, a Process occurring *within* a System, Technology applied *to* Systems, a Model representing a System or an aspect of one, and an Implementation realizing a System's design. These are the relationships relevant to this document's architectural scope, not the complete definitions of those concepts: in particular, a Model may represent another subject in reality, and Modeling does not require that subject to be a System. System is defined first and has the most edges here because this document is organized around architectural reasoning about Systems.

This centrality reflects two distinct things that should not be conflated:

- **Architectural centrality within this document's scope**: System is the organizing subject for reasoning about the design, Structure, Architecture, and Implementation of Systems. This does not make System the source of meaning for every related concept. A Model may represent a System, an aspect of a System, or another selected subject in reality; the subject need not qualify as a System. Modeling therefore does not require a System to exist as its subject, and the existence of a Model does not establish that its subject is a System. System is central here because this document treats architectural reasoning about Systems, not because every form of modeling presupposes one.

- **Graph centrality** (as in graph theory): the node with the most edges. System has this property in the conceptual graph because this document is organized around architectural reasoning about Systems. The graph's edge count is a consequence of that scope, not evidence that every other concept depends on System. Knowledge, Science, and Abstraction are meaningful independently of any particular System: knowledge exists before any System is built using it, scientific methodology operates on domains far removed from system design, and a model can represent a subject that is not a System. The graph should therefore be read as a map of the relationships relevant to this document's scope, not as a claim that nothing exists or can be modeled outside System.

### Terminology Layer Placement
Consistent with the Terminology document's classification:

- **System**, **Abstraction**, and **Model** are treated as Scientific Terms: their meanings are grounded in established academic traditions (systems theory, cognitive science, philosophy of science), defined with explicit boundaries, and intended to be falsifiable and open to criticism and revision.
- **Technology** and **Architecture** are treated as Technology Terms: they name applied practices and engineering approaches rather than freestanding scientific concepts, though both are defined with more precision than typical technology terminology.
- **Framework** and **Implementation** are treated as Technology Terms for similar reasons.
- **Protocol** is treated as a Scientific Term by the Protocol document's own argument; this document defers to that classification.
- **Knowledge** and **Science** are treated as Scientific Terms by the nature of the concepts themselves.
- **Ecosystem** is treated as a Scientific Term: its meaning is established in ecology — a biological community together with its physical environment as one unit — and this document extends it along the same structural lines rather than coining a new sense; the industry's marketing usage is a Business Term ([Terminology → Business Terms](../terminology/terminology.md#business-terms)).
