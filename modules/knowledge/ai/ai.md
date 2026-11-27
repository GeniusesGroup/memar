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

## Relation to Language

An AI system may process expressions in human, programming, musical, or other languages. That ability does not make AI a Language, and the word *Language* in *Large Language Model* does not restrict a model to prose in human languages. A model's demonstrated competence depends on its training, representation, and task. Language structure can support learning and generation, but shared structure does not imply identical understanding across languages or modalities.

## Boundaries

- Intelligence remains the quality described by Framework; AI describes artificial systems and methods that implement related capabilities.
- Agency remains the owner of agentive roles and delegated responsibility; an AI Model is not automatically an Agent.
- Agency chooses, orders, and expands the Content bag used by the optional transform.
- Content remains the owner of content identity and media representation; language identities remain in Language.
- Vendor APIs, adaptors, and execution hosts are implementation choices, not definitions of AI.
