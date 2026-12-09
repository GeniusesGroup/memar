---
Title: "Attention"
Labels: Draft
Start Date: "2026-12-08"
---
# Attention

## Abstract
**Attention** is the cognitive process that prioritizes representations: a standing orientation held on something while other processes run. An awareness discipline is attention of that kind — not an operation that produces material, but a change in how the processes it accompanies treat material.

## Explanation

### Awareness Disciplines
Each discipline is named as awareness *of* something:

- **Assumptions** — holding assumptions visible and provisional while perceiving, recalling, or reasoning; the discipline under which thinking's finding of assumptions does its work, and under the discourse norm against assuming the other participant's state.
- **Goal** — keeping the end a process serves present so drifting means are noticed as drifts; relevance and significance are judged against the goal it holds in view.
- **Medium** — remembering that material crossing between cognitive systems is transformed by what carries it, including that the medium's language is not identical with the representation in which a system does its best thinking.
- **Self** — holding one's own cognition as material (what was perceived, assumed, recalled, concluded, and whether the reasoning holds) — standards and operations re-targeted onto the system's own processes.

The class is open. Disciplines without processes contemplate nothing; processes without disciplines run unexamined.

### Boundary
Attention is not thinking: thinking manipulates representations toward an end ([Thinking](../thinking/thinking.md)). Attention is not Decision Making: decision making closes an open field ([Decision Making](../decision_making/decision_making.md)). Attention is not Reasoning: reasoning derives conclusions statelessly from committed premises ([Reasoning](../reasoning/reasoning.md)). Attention changes how those processes treat material while they run.

### Label-Driven Candidate Proposal
When material enters Mind carrying one or more Labels, Attention mechanically proposes related addressable Identifiers (Content, Module, Rule, or other typed things) from a Graph-backed rule network — not limited to static human-authored single-label declarations. Both human authors and running system processes can declare rules and evolve them dynamically during work through:

- **Services**: [`Declare_Candidate_Proposal_Rule`](services/declare-candidate-proposal-rule/protocol/declare-candidate-proposal-rule.kh), [`Attach_Condition_Clause`](services/attach-condition-clause/protocol/attach-condition-clause.kh), [`Attach_Proposed_Target`](services/attach-proposed-target/protocol/attach-proposed-target.kh), and [`Propose_Candidates_For_Labels`](services/propose-candidates-for-labels/protocol/propose-candidates-for-labels.kh).
- **Graph Edges**: `rule-requires-condition`, `condition-requires-label`, `condition-includes-condition` (combining [`Condition_Operator`](protocol/condition-operator.kh) `All` / `Any` / `None` so compound conditions such as `x AND y` or `(x AND y) AND z` fire distinct rule sets), `rule-proposes-label`, `rule-scopes-type`, and `rule-proposes-identifier`.

Proposal is strictly mechanical and stateless: it never forces inclusion and reads no bodies. [Decision Making](../decision_making/decision_making.md) judges Yes/No over the returned [`Proposed_Candidates`](protocol/proposed-candidates.kh) before stateless [Reasoning](../reasoning/reasoning.md) runs. This replaces workflow-specific context-assembly widgets under Agency.
