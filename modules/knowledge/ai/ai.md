# Artificial Intelligence

## Definition

Artificial Intelligence (AI) is the domain of artificial computational systems and methods that realize capabilities associated with intelligence. An AI model is one replaceable component of such a system; it is not by itself the system, its agency, or its authority.

## Ownership

- [Framework](../framework/framework.md) owns Intelligence as a quality of cognition.
- [Agency](../../management/agency/agency.md) owns agents, authority, delegation, and responsibility.
- [Content](../content/content.md) owns content identity and representation.
- [Language](../language/language.md) owns language systems and their signs, conventions, and expressions.
- [Cognition](../cognition/cognition.md) owns cognitive processes such as memory and learning. Persistent model runtime state is a separate AI-produced Content concern.

## Code model

- [`AI_Model_Family`](protocol/model-family.kh) uses the shared User identity for a model family.
- [`AI_Model_Artifact`](protocol/model-artifact.kh) identifies a released model as Content associated with its family.
- [`AI_Corpus_Model`](protocol/corpus-model.kh) and [`AI_Executive_Model`](protocol/executive-model.kh) are distinct model roles.
- [`AI_Corpus_Preparation`](protocol/corpus-preparation.kh) is derived Content with source provenance; [`AI_Corpus_Model_Training`](protocol/corpus-model-training.kh) relates it to the corpus model built from it.
- [`AI_Model_State`](protocol/model-state.kh) identifies model-produced state with Content provenance.
- Optional [corpus query](../../../modules-plugable/knowledge/ai/corpus-query/README.md) explicitly receives both corpus and executive models and returns answer Text with supporting Content identities.

The core does not define a universal runtime-state transfer contract. [LatentPort](https://arxiv.org/abs/2609.25053) reports a bounded transfer experiment on a single architecture-matched model pair; it does not establish a portable state ABI. The corpus/executive split in [MeMo](https://arxiv.org/abs/2605.15156) motivates distinct model roles, represented above without claiming that a corpus model is human memory or canonical knowledge.
