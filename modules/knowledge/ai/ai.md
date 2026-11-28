# Artificial Intelligence

## Definition and scope

**Artificial Intelligence (AI)** is the area of designed systems and methods that implement capabilities associated with intelligence through artificial computational means. Depending on context, “AI” can refer to the field, a capability, a model, or a system; those meanings should be made explicit instead of collapsed into one object.

This module owns the conceptual distinctions that make AI systems intelligible across implementations. It does not redefine **Intelligence**, which Memar's [Framework](../framework/framework.md) models as a quality of cognition, nor does it claim that artificial systems own intelligence as a separate substance. AI names an artificial realization and its surrounding technical area; Intelligence names a quality attributed to cognitive activity.

## Related concepts

- **AI system**: a system whose artificial computational design realizes one or more capabilities associated with intelligence. “AI” does not by itself identify a particular system or its boundary.
- **AI model**: a model component used by an AI system to produce or transform representations. A model may contribute capability without containing the complete system, its goals, its authority, or its responsibility.
- **AI Agent**: a system occupying an agentive role under [Agency](../../management/agency/agency.md). A model may be part of an AI Agent, but the model and Agent are not interchangeable.
- **AI capability**: a bounded operation provided by an artificial system. Capabilities can be optional modules and can change without redefining AI as a whole.

Agency owns Agency, Agent, Principal, delegation, responsibility, and authority when AI systems participate in agentive work. Content owns Content identity and media facets; Language owns language identity. These boundaries let one AI system work with many kinds of knowledge and expression while each concern keeps its own owner.

## Core and optional realization

The core `modules/knowledge/ai` module owns AI's conceptual model and its relations to Intelligence, Model, System, Agency, Content, and Language.

The optional [`modules-plugable/knowledge/ai`](../../../modules-plugable/knowledge/ai/ai.md) module currently supplies a stateless Content transform: an ordered bag of input Contents enters; output Contents and relating edges leave. It does not choose the bag, own session history, or decide the need-more loop. Agency composes context and expands an incomplete request; Content owns the resulting content and relations.

Other capabilities can be added when their boundaries and owners are clear. The pair of modules is an extension seam, not a claim that every AI-related concern belongs under AI.

## Decomposing AI systems

An AI system can compose replaceable models with separately managed sources, corpus-derived model artifacts, query control, and runtime state. These are candidate responsibility boundaries, not modules merely because they have separate names. A boundary earns a module when it owns a distinct responsibility, contract, or lifecycle, under [Modeling → Concept Existence vs. Model Existence](../modeling/modeling.md#concept-existence-vs-model-existence) and [Modularity → One Owner](../modularity/rules/one-owner/one-owner.md).

The connected concepts keep their own homes. [Knowledge](../knowledge.md) owns what knowledge is and how it differs from its representations. [Cognition](../cognition/cognition.md) owns cognitive activity and its processes, including thinking, perception, attention, memory, and learning. [Computer Memory](../../computer/memory/memory.md) owns bounded retention of computational state. A cognitive memory process, a canonical knowledge source, a trained model artifact, a model's input-conditioned runtime state, and the computer capacity that retains bytes are different concerns. Language owns language systems, not a model's complete internal representation.

### A candidate knowledge-integration architecture

[MeMo: Memory as a Model](https://arxiv.org/abs/2605.15156) provides a more specific design example than a generic “memory is separate” claim. It divides work between a Generator that prepares a corpus, a trained Memory model that encodes that preparation, and a frozen Executive model that decomposes user queries, queries the Memory model, and synthesizes an answer. The Executive can be treated as a black box: MeMo communicates with it through input and output, without reading or changing its parameters or logits. The tested Executive models include Qwen2.5-32B-Instruct and Gemini-3-Flash; the trained corpus model is Qwen2.5-14B-Instruct, with smaller 1.5B variants also evaluated. The paper evaluates BrowseComp-Plus, NarrativeQA, and MuSiQue.

The useful Memar inference is a build and runtime boundary around a **corpus model**, not a claim that a model literally remembers like a person:

```text
Authorized source corpus
        │
        ▼
Corpus preparation and evidence checks
        │
        ▼
Versioned training material ──► Corpus model candidate ──► Evaluation and release
                                                           │
User question ──► Executive / controller ◄── query protocol┘
        │                     │
        └─────────────────────┴──► answer with evidence and provenance
```

MeMo's preparation pipeline extracts facts, consolidates overlap, verifies and rewrites material, surfaces entities, and synthesizes cross-document relations into question–answer “reflections.” This training material is a derived artifact; it is not the source corpus and should not become its replacement. A Memar implementation should retain source identity, location, access rights, and transformation lineage beside the derived material. MeMo's paper says its generated question–answer pairs do not embed document identifiers or watermarks; that is useful for evaluation but means the trained model alone is not a source-attribution mechanism. A separate evidence relation is needed when answers must be auditable, corrected, or removed after a source is withdrawn.

### Separate build, query, and update responsibilities

The following decomposition is a Memar design inference from MeMo's methods, not a protocol the paper standardizes:

| Responsibility | Owns | Boundary to keep |
| --- | --- | --- |
| Source corpus | The authoritative material, identity, permissions, and source revisions. | Do not overwrite source knowledge with generated training pairs or model weights. |
| Corpus preparation | Extraction, consolidation, verification, entity linking, and cross-source synthesis. | Emit versioned derived material with links to source evidence and preparation lineage. |
| Corpus model | A queryable model artifact built from one declared preparation and training lineage. | It is replaceable learned representation, not canonical truth, source storage, or the executive model. |
| Executive model | General task interpretation, query decomposition, reasoning over returned material, and user-facing synthesis. | It can use the corpus model through a stable input/output contract without sharing its weights or lifecycle. |
| Query controller | Sub-query limits, stage transitions, budgets, retries, candidate narrowing, and stop conditions. | These are workflow policy; they should not be hidden inside either model's weights. |
| Evidence/provenance | Support for claims, source links, corpus revision, model revision, and preparation lineage. | Preserve this alongside parametric compression because model outputs do not recover provenance reliably. |
| Release/evaluation | A candidate model's test results, scope, known limits, and promotion decision. | Replace a released artifact only under the owning lifecycle; never treat a training run as its own acceptance evidence. |

In MeMo, inference has three stages: grounding through clue-probing sub-questions, entity identification through targeted follow-ups, then seeking supporting facts and synthesizing. Its authors report that unstructured one-shot or multi-turn querying was unreliable for their compositional tasks. The actionable interface lesson is that the controller and the corpus model need an explicit protocol: requests should name the query and constraints; responses should distinguish an answer from uncertainty and, in a Memar design, carry evidence references and the exact corpus/model revisions. Budgets and termination conditions belong to the controller. The precise fields are still an interface to model before a service is declared.

The paper also explores merging independently trained corpus models as a cheaper update path. In its two-part NarrativeQA experiment, the best reported merge configuration saved compute but trailed full retraining by 11.0% with Qwen2.5-32B-Instruct and 19.1% with Gemini-3-Flash; it still beat the retrieval baselines in that setting. Therefore merging is a candidate update strategy with a measured quality/compute tradeoff, not a transparent or lossless append. A Memar corpus-model release should name the source corpus revisions, preparation version, base model, training or merge recipe, evaluation scope, and predecessor it replaces.

MeMo's measured limits matter to the architecture: each new corpus incurs upfront training; results may vary outside its evaluated domains and model families; performance is bounded by the corpus model's representational capacity; and sufficiently large or information-dense corpora may exceed a fixed-size model's capacity. Its constant inference cost follows from querying a fixed-size trained model rather than scanning a corpus-sized index; it does not mean corpus ingestion or training is constant-cost.

### Runtime state is a separate transfer problem

[LatentPort](https://arxiv.org/abs/2609.25053) studies a different object from MeMo. It transfers input-conditioned persistent inference state between one architecture-matched Qwen3.5 Base 4B→9B pair: translated attention key/value caches, directly reused Gated DeltaNet recurrent matrices and convolution history, plus a small learned correction. On 64 PG19 documents the recurrent-state package reduced teacher-forced negative log-likelihood by about 0.747 nats per token relative to translated KV alone. The final corrected handoff remained 0.076 nats per token above native 9B; it missed the paper's own near-native gate. Evidence is one direction, one matched model pair, a 4K-token prefix, and 64 teacher-forced continuation tokens. Free-generation equivalence, a 16K run, cross-family transfer, and a general state interface remain unproven.

The Memar inference is to keep **model runtime state** separate from a corpus model and from cognitive Memory. Runtime state is a snapshot conditioned on a particular processed input and implementation; a corpus model is a separately trained artifact intended to answer queries across a corpus. A future state-transfer capability needs an explicit source/target model and runtime identity, state-format and geometry compatibility, input-position/context metadata, a translator/version where conversion is required, and a receiver-side behavioral acceptance check. Shape equality permits an attempted handoff but does not prove functional compatibility; tensor reconstruction error alone is not an adequate acceptance measure. Free-generation tests and replication across independent model pairs are required before generalizing the interface. Until then, state transfer is an experimental adapter between declared model pairs, not a universal “portable state” promise.

### What the evidence changes in Memar

The papers support concrete questions and seams for future implementation:

- Keep source knowledge, generated preparation material, trained corpus models, executive models, controller policy, evidence links, and runtime snapshots separately identifiable and separately versioned.
- Make model artifacts reproducible enough to trace to corpus revisions, preparation steps, base-model revision, training or merge procedure, evaluation, and known limitations.
- Define a black-box query contract between the executive model and corpus model; keep multi-step orchestration and budget policy outside the model weights.
- Require provenance and permission checks around corpus ingestion, training, query-time evidence, and source removal. Parametric compression can make attribution and correction harder, as MeMo itself notes.
- Treat model upgrades as replaceable components only when their interfaces and acceptance criteria hold. Model replacement must preserve access to external knowledge, evidence, and experience records whose lifecycle is independent of the model.
- Treat runtime-state transfer as its own optional capability with explicit compatibility declarations and behavioral verification. The evidence supports a narrow handoff experiment, not a shared state ABI today.

These are proposed boundaries and lifecycle requirements, not claims that Memar already has corpus-model, controller, provenance, or state-transfer modules. Those modules should be created only when each contract and owner is modeled. The distinction qualifies the [LinkedIn post's forecast](https://www.linkedin.com/posts/simon-villani_i-think-llms-will-eventually-become-one-of-share-7531665745160601600-xxu8/): model replaceability is a useful design aim, while the papers demonstrate two bounded techniques rather than proving that models will become commodities or that accumulated “memory” will always be the most valuable asset.

## Relation to Language

An AI system may process expressions in human, programming, musical, or other languages. That ability does not make AI a Language, and the word *Language* in *Large Language Model* does not restrict a model to prose in human languages. A model's demonstrated competence depends on its training, representation, and task. Language structure can support learning and generation, but shared structure does not imply identical understanding across languages or modalities.

## Boundaries

- Intelligence remains the quality described by Framework; AI describes artificial systems and methods that implement related capabilities.
- Agency remains the owner of agentive roles and delegated responsibility; an AI Model is not automatically an Agent.
- Agency chooses, orders, and expands the Content bag used by the optional transform.
- Content remains the owner of content identity and media representation; language identities remain in Language.
- Vendor APIs, adaptors, and execution hosts are implementation choices, not definitions of AI.
