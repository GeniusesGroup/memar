---
Title: "Reasoning"
Labels: Draft
Start Date: "2026-12-09"
---
# Reasoning

## Abstract
**Reasoning** is the stateless cognitive process of deriving or testing conclusions from explicit premises and governing rules under standards of validity, soundness, and sufficiency. Each reasoning pass operates only on the explicit, bounded material supplied to it — never on hidden session history — and produces conclusions, justifications, or explicit requests for missing premises.

## Explanation

### Boundary
Reasoning is distinct from its neighboring modules under [Mind](../mind.md):

- **[Thinking](../thinking/thinking.md)** owns the general elementary operations over representations (comparison, mapping, decomposition, generation, instantiation, ordering, inference, criterion application, discrepancy noticing). Reasoning uses those operations in a justificatory, premise-grounded discipline without owning them.
- **[Attention](../attention/attention.md)** owns orientation and candidate-proposal channels that surface candidate identifiers before reasoning begins.
- **[Decision Making](../decision_making/decision_making.md)** owns closing an open field into a commitment, including Yes/No judgment over which proposed candidates enter a reasoning pass.
- **[Transform](../transform/transform.md)** owns the computational bag-to-Contents+edges execution face of a runtime system. A reasoning pass may be realized through one or more Transform calls; Reasoning owns the stateless premise/outcome/need-more contract, not the computational transport.
- **[Agency](../../management/agency/agency.md)** owns delegation, authority, responsibility, and acting on behalf of a principal. Agency does not own reasoning or premise selection.

### Statelessness & Pre-Compiled Additive Capabilities
A reasoning pass carries no hidden conversation or session state. Every premise, rule, or pre-compiled additive capability (`Compiled_Capability_Identifiers` — formal languages like Khayyam/Python or operational skills like driving a car/truck) that a conclusion depends on must be explicitly present in that pass's input ([`Reasoning_Step`](protocol/reasoning-step.kh)). Capabilities are compiled once and cached (`Compile_Capability_Pack` / `Resolve_Compiled_Capability`) rather than recompiled from raw prose per call. When supplied premises are insufficient to support a conclusion, [`Run_Reasoning_Step`](services/run-reasoning-step/protocol/run-reasoning-step.kh) does not fabricate or rely on unstated memory; it emits an explicit [`Need_More_Material`](protocol/need-more-material.kh) impasse so additional candidates can be proposed, judged by Decision Making, and supplied to a fresh stateless reasoning pass. Produced outcomes are then tested independently by [Verification](../verification/verification.md) before commitment or command emission onto a target `Timeline`.
