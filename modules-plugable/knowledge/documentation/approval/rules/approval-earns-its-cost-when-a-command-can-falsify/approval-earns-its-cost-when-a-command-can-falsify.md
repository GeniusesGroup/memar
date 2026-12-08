---
Title: "An Approval Earns Its Cost When a Command Can Falsify the Claim"
Start Date: 2026-11-01
---
# An Approval Earns Its Cost When a Command Can Falsify the Claim
A rule of this repository, held for [Approval](../../approval.md), which owns the claim in [Approval Requires a Reviewer Who Did Not Do the Work](../../approval.md#approval-requires-a-reviewer-who-did-not-do-the-work). This rule states the check a task applies before it asks for an approval.

## The rule
- **Ask for an approval when a command can show the claim false if it were false.** An independent verdict earns what it costs there, because the reviewer's finding is then a command's result and not a reading.
- **A claim that only reading decides** (a wording fix, a broken link, a rename) can still be approved on a verdict that rests on reading, but it rarely earns the second party: the task's own check of it is what decides whether it is right.
- **When it is unclear which of the two it is, ask the reviewer.** That question is one of the things a reviewer is for.
- **For an abstraction or structural review, the reviewer reads the changed source and reconstructs the graph independently.** Do not accept the implementer's report as evidence. For every changed abstraction signature, record the referenced name, its source declaration, and whether that declaration is an Abstraction; follow every inclusion and composition edge to its owner; inspect affected realizations and importers; and compare the resulting graph with the owner's latest direction.
- **The reviewer tries to falsify the proposed model.** State the strongest concrete counterexample or semantic ownership concern found, even when it is resolved; separate confirmed findings from assumptions, machine-check results, and unsupported claims. A verdict must name the source paths and the checks actually performed, plus what those checks cannot establish. A clean parser or content check does not prove semantic correctness.
- **Decompose work by independent seams when doing so reduces cognitive load.** The integrator owns boundary decisions and reconciles the seams. The final reviewer is fresh and reviews the integrated source, not only subtask reports. Use one reviewer for one coherent changed graph rather than asking several reviewers to repeat the same checklist.

## Why it exists
A reviewer is a second cognitive system, and its start-up costs the task's context and the owner's budget. Spent on a claim the task could check with one command of its own, the cost buys nothing the command does not.

## Keep it or drop it
An organization may ask for an approval of every content. It then pays the second party's cost for claims that reading settles, and the approvals it collects say no more than the task's own check.

## What this rule does not claim
- It does not forbid an approval of a claim that reading decides; it says such an approval rarely earns its cost.
- It does not say who the reviewer is; [A reviewer has not seen the work](/modules-plugable/management/agency/rules/reviewer-is-a-fresh-sub-agent/reviewer-is-a-fresh-sub-agent.md) does.
