# Artificial Intelligence

## Definition and scope

**Artificial Intelligence (AI)** is the area of designed systems and methods that implement capabilities associated with intelligence through artificial computational means. Depending on context, “AI” can refer to the field, a capability, a model, or a system; those meanings should be made explicit instead of collapsed into one object.

This module owns the conceptual distinctions that make AI systems intelligible across implementations. It does not redefine **Intelligence**, which Memar's [Framework](../framework/framework.md) models as a quality of cognition, nor does it claim that artificial systems own intelligence as a separate substance. AI names an artificial realization and its surrounding technical area; Intelligence names a quality attributed to cognitive activity.

## Related concepts

- **AI system**: a system whose artificial computational design realizes one or more capabilities associated with intelligence. “AI” does not by itself identify a particular system or its boundary.
- **AI model**: a model component used by an AI system to produce or transform representations. A model may contribute capability without containing the complete system, its goals, its authority, or its responsibility.
- **AI Agent**: a system occupying an agentive role under [Agency](../../management/agency/agency.md). A model may be part of an AI Agent, but the model and Agent are not interchangeable.
- **AI capability**: a bounded operation provided by an artificial system. Capabilities can be optional modules and can change without redefining AI as a whole.

Agency owns Agency, Agent, Principal, delegation, responsibility, and authority. AI does not own those concepts merely because an AI system participates in them. Content owns the identity and media facets of Content. Language owns language identities. These boundaries let one AI system work with many kinds of knowledge and expression without turning all of them into AI concepts.

## Core and optional realization

The core `modules/knowledge/ai` module owns AI's conceptual model and its relations to Intelligence, Model, System, Agency, Content, and Language.

The optional [`modules-plugable/knowledge/ai`](../../../modules-plugable/knowledge/ai/ai.md) module currently supplies a stateless Content transform: an ordered bag of input Contents enters; output Contents and relating edges leave. It does not choose the bag, own session history, or decide the need-more loop. Agency composes context and expands an incomplete request; Content owns the resulting content and relations.

Other capabilities can be added when their boundaries and owners are clear. The pair of modules is an extension seam, not a claim that every AI-related concern belongs under AI.

## Decomposing AI systems

An AI system can compose replaceable models and other capabilities with separately managed knowledge, retained experience, reasoning, and computation. These are candidate responsibility boundaries, not synonyms for parts of an AI model and not modules merely because they have separate names. A boundary earns a module when it owns a distinct responsibility, contract, or lifecycle, under [Modeling → Concept Existence vs. Model Existence](../modeling/modeling.md#concept-existence-vs-model-existence) and [Modularity → One Owner](../modularity/rules/one-owner/one-owner.md).

The connected concepts keep their own homes. [Knowledge](../knowledge.md) owns what knowledge is and how it differs from its representations. [Cognition](../cognition/cognition.md) owns cognitive activity and its processes, including thinking, perception, attention, memory, and learning; the name of a process does not make it an AI-only capability. [Computer Memory](../../computer/memory/memory.md) owns bounded retention of computational state. Those meanings of memory are related but distinct: a cognitive process, a retained knowledge artifact, a model's parameters or runtime state, and the computer capacity that retains bytes must not be collapsed into one component. Language similarly owns language systems, not a model's complete internal representation.

Two recent papers illustrate specific seams without establishing a universal architecture:

- [MeMo: Memory as a Model](https://arxiv.org/abs/2605.15156) reports a separately trained memory model that encodes corpus-derived reflections and can be queried by a separate LLM, including a proprietary model, without changing that LLM's weights. It supports treating a corpus-derived retrieval/knowledge component as separable in that design. It does not establish a general autobiographical memory, a universal memory interface, or one memory design for all AI systems.
- [LatentPort](https://arxiv.org/abs/2609.25053) reports transfer of recurrent and attention-cache state between a geometry-matched Qwen3.5 4B→9B model pair. This is evidence for a model-runtime-state handoff in the tested setting; it does not establish a general cross-model state format, equivalence under free generation, or that model state is the same thing as cognitive memory.

The broader proposal that model, knowledge, memory, reasoning, and computation should be independently managed is an architectural direction, not a result proven by either paper. Memar should model and connect those responsibilities separately as their contracts and owners become clear, allowing a system to replace a model without assuming that every other capability or retained artifact must share its lifecycle.

## Relation to Language

An AI system may process expressions in human, programming, musical, or other languages. That ability does not make AI a Language, and the word *Language* in *Large Language Model* does not restrict a model to prose in human languages. A model's demonstrated competence depends on its training, representation, and task. Language structure can support learning and generation, but shared structure does not imply identical understanding across languages or modalities.

## Boundaries

- Intelligence remains the quality described by Framework; AI describes artificial systems and methods that implement related capabilities.
- Agency remains the owner of agentive roles and delegated responsibility; an AI Model is not automatically an Agent.
- Agency chooses, orders, and expands the Content bag used by the optional transform.
- Content remains the owner of content identity and media representation; language identities remain in Language.
- Vendor APIs, adaptors, and execution hosts are implementation choices, not definitions of AI.
