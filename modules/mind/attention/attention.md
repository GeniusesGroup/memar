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
When material enters Mind carrying one or more Labels, a module or developer who owns a Label can declare a [`Label_Candidate_Rule`](protocol/label-candidate-rule.kh) through [`Register_Label_Candidate_Rule`](services/register-label-candidate-rule/protocol/register-label-candidate-rule.kh). [`Propose_Candidates_For_Labels`](services/propose-candidates-for-labels/protocol/propose-candidates-for-labels.kh) then mechanically surfaces related addressable Identifiers (Content, Module, Rule, or other typed things) carrying the declared related Labels as initial [`Proposed_Candidates`](protocol/proposed-candidates.kh). Proposal is strictly mechanical and stateless: it never forces inclusion and reads no bodies. [Decision Making](../decision_making/decision_making.md) judges Yes/No over those candidates before stateless [Reasoning](../reasoning/reasoning.md) runs. This replaces workflow-specific context-assembly widgets under Agency.
