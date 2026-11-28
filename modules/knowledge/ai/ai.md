# Artificial Intelligence

## Abstract

Artificial Intelligence (AI) is the design of computational systems whose behavior performs tasks associated with intelligent activity. An AI system is an organized whole; an AI model is one component whose learned or specified transformation contributes to that whole. Neither a model nor one successful output is, by itself, the complete system.

## The model is a component

A model is defined by a learned or specified mapping from inputs to outputs, together with the parameters and assumptions that realize it. A released model artifact, an execution of that artifact, and the state accumulated during an execution are different things. The artifact can be versioned and replaced; an execution is situated in a process; its input-conditioned state reflects what that execution has already processed.

This separation matters when a model is updated or exchanged. A model with a new release may have different capabilities or failure modes. A state produced by one model may depend on its architecture and representation, so it cannot be assumed readable by another model merely because both accept similar prompts. A useful boundary must name what is being exchanged and how the receiver's behavior will be judged.

The word *language* in *large language model* does not mean that the model is limited to human prose. Programming expressions, mathematical notation, and other structured symbol systems can also be represented as token sequences and learned from. Whether a model handles them well depends on its training material, tokenization, objective, and evaluation; recognizing a sequence pattern is not the same as executing its rules or interpreting it as a person would.

## Knowledge outside model parameters

Information used by an AI system can exist in more than one form. The authoritative source material, material prepared from those sources, a trained model that compresses some of that material into parameters, and a live execution state do not have the same authority or lifecycle.

MeMo makes this separation concrete. In its preparation phase, a Generator model extracts facts, consolidates overlap, verifies and rewrites material, surfaces entities, and synthesizes cross-document relationships into training examples. Those examples train a separate Memory model. At query time, a frozen Executive model decomposes a complex question and queries the Memory model through three stages: grounding with atomic clue questions; entity identification through follow-up questions that narrow candidates; then targeted evidence seeking and answer synthesis. Each stage has its own interaction budget. The Executive can be treated as a black box; the method does not require access to its weights or output logits. The reported inference cost is independent of corpus size for a fixed-size Memory model, while preparation and training remain upfront work. [MeMo, version 2](https://arxiv.org/html/2605.15156v2) evaluates this design on three question-answering benchmarks.

The name *Memory model* describes its role in that architecture; it does not make the trained artifact the original source, guarantee accurate recall, or provide source attribution. MeMo's generated training examples do not carry source document identifiers. A system that needs auditable answers must preserve source lineage beside the derived material and model, and must establish any answer-to-source evidence separately. Learned compression can make information useful without making its origin recoverable.

## Querying is a separate responsibility

The Generator, corpus, and Executive models have different responsibilities. The Generator prepares a derived training representation from sources; the corpus model is trained to answer queries against that representation; the Executive model interprets a user's request, asks for relevant information, and composes an answer. MeMo reports that complex queries benefit from a structured multi-turn protocol: one broad query is not reliably equivalent to a sequence of targeted questions and synthesis.

This suggests a modular seam, not a universal recipe. A corpus-query operation should have a clear input and output; a controller that decides how many sub-queries to issue, how to follow up, when to stop, and how to handle uncertainty is a separate responsibility. A single service call should not silently claim to perform the whole reasoning loop when the caller owns that policy.

## Runtime state is not a portable memory format

LatentPort studies a different object from MeMo: persistent inference state conditioned on a model's processed input. Its reported handoff translates attention state and reuses recurrent and convolution state between one geometry-matched Qwen3.5 Base 4B-to-9B pair. The resulting continuation improved over translated attention state alone, but remained 0.076 nats per token above native 9B and failed the paper's near-native gate. The evidence is one direction, one model pair, and teacher-forced continuation; a general state interface and free-generation equivalence remain unproven. [LatentPort](https://arxiv.org/html/2609.25053v1)

The result makes model state worth representing independently, while also setting a limit: state transfer is a compatibility problem to establish for specific producers and receivers, not an automatic property of model artifacts. Matching tensor shapes or using related model names is not sufficient evidence that a receiving model will behave as if it had processed the same history.

## Replaceability has conditions

Separating model artifacts, prepared source material, execution state, and query contracts makes replacement possible. It does not make components interchangeable or guarantee that an upgrade preserves behavior. A replacement needs a compatible contract, declared lineage, evaluations appropriate to its role, and a way to detect what changed. The persistent value of an AI system may therefore lie partly outside its current model, but whether accumulated material is valuable depends on its provenance, access rights, quality, and ability to be carried forward.

The papers demonstrate two bounded forms of modularity: knowledge can be prepared into a separately queryable model, and some inference state can be handed between a specific pair of related models. They motivate a component architecture without establishing that every kind of knowledge, reasoning, or state is independently portable.
