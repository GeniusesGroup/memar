---
Title: "Requirement Context"
Labels: Draft
Start Date: 2026-11-09
---
# Requirement Context
A rule held for [Modeling](../../modeling.md), for reopening a requirement before modeling its proposed mechanism.

## The rule
- **Before committing to a model of a requirement, identify the outcome it is meant to improve, the people or concerns affected, the context in which the problem occurs, and what evidence would show that the outcome changed.** Preserve the requirement's original wording where it carries a distinction that a paraphrase might erase.
- **Reopen the reasoning behind the requirement with at least one of these questions:** what becomes better and for whom; what larger question this answer serves; or whose problem the request addresses. Follow an answer to its premise when the answer itself depends on an earlier unresolved choice.
- **Separate the intended outcome and observed problem from a proposed mechanism.** Treat a requested database field, screen, endpoint, service, workflow, label, or other solution as a candidate answer to the problem. Ask what need it serves and whether another mechanism or domain distinction could serve that need.
- **Record constraints and competing interests separately from the desired outcome.** A legal obligation, physical limit, compatibility need, policy choice, and individual preference can all affect a solution but make different claims; identify their source and whom they bind.
- **When the requester cannot answer or evidence is unavailable, state the interpretation the proposed model assumes.** Keep the requested mechanism visible as requested, keep the inferred problem distinct from it, identify which model boundaries depend on the inference, and name what observation or answer could revise it.
- **Do not invent an underlying problem and present it as the requester's intent.** If the assumption materially changes the work and cannot be bounded safely, leave it as an open question on the Task and continue only with work that does not depend on resolving it.

## Why it exists
The last link in a prior chain of reasoning may solve the wrong problem; exposing that chain makes the model's premise inspectable. Requirements often arrive as the conclusion of an unstated sequence of choices. Preserving the requested outcome, affected parties, constraints, evidence, and uncertain interpretation lets a modeler challenge that sequence without silently replacing the request with a preferred solution.
