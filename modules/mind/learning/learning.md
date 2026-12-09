---
Title: "Learning"
Labels: Draft
Start Date: "2026-12-08"
---
# Learning

## Abstract
**Learning** is the cognitive process that changes a system so later performance differs — retention, update, and acquisition of lasting structure. It is not thinking, not Modeling's Model concept, and not the Transform call that applies acquired structure to a Content bag.

## Explanation

### Three Complementary Regimes
Learning in Memar operates across three distinct regimes under one conceptual boundary:
1. **Non-Parametric Structural Adaptation (Online, Zero Weight Updates)**: During normal system operation, verified experience updates inspectable external structure in the Graph — for example, [`Compile_Attention_Rule_From_Miss`](services/compile-attention-rule-from-miss/protocol/compile-attention-rule-from-miss.kh) turns a resolved `Need_More_Material` impasse into a Graph-backed Attention candidate-proposal rule so future runs surface the needed material mechanically without retraining weights.
2. **Additive Capability Compilation & Caching (Compile-Once, Invoke Many)**: Any additive [`Capability_Pack`](protocol/capability-pack.kh) — whether a formal language (Khayyam, Python), an expressive language (body language), or an operational skill (driving a car or truck, emitting command `Content`s onto a `Timeline`) — is compiled **once** via [`Compile_Capability_Pack`](services/compile-capability-pack/protocol/compile-capability-pack.kh) into a cached, version-pinned [`Compiled_Capability_Artifact`](protocol/compiled-capability-artifact.kh) for the execution substrate, resolved from cache via [`Resolve_Compiled_Capability`](services/resolve-compiled-capability/protocol/resolve-compiled-capability.kh), and invalidated on source change via [`Invalidate_Compiled_Capability`](services/invalidate-compiled-capability/protocol/invalidate-compiled-capability.kh). Human-readable source material is never recompiled on every runtime call.
3. **Parametric Foundation Acquisition**: Training or updating a compact cognitive foundation that masters general cognitive operations, in-context formal-language and skill adherence, premise grounding, and epistemic abstention — rather than memorizing volatile domain trivia or programming-language syntax in static weights.

### Boundary
Thinking may intertwine with learning without collapsing into it ([Thinking → Boundary](../thinking/thinking.md#boundary)). [Modeling](../modeling/modeling.md) owns the general Model concept (a representation for a purpose). This module owns how lasting structure is acquired (both non-parametric Graph adaptation and parametric acquisition) and its standing artifacts. Acts live under `services/` as full Service contracts (`Compile_Attention_Rule_From_Miss`, `Train_Corpus_Model`, `Generate_Corpus_Preparation`, `Produce_Model_State`, and `Query_Corpus`) ([protocol-folder](../../knowledge/protocol/rules/protocol-folder/protocol-folder.md)), not in the module's main `protocol/`. [Transform](../transform/transform.md) owns applying acquired structure as a stateless bag→Contents+edges operation. Writing a note or a commit externalizes material; whether any learning process retained it is a separate fact.
