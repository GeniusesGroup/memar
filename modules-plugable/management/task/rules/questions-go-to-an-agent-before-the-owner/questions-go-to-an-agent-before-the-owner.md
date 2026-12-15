# A question reaches the owner only after an agent has tried it
Status: Draft

## The rule
Before bringing a question to the owner, check the owning material and try to resolve it with the current agent or an available reviewer. If independent judgment is still needed, hand the focused question, evidence, constraints and the lead's provisional view to an agent on the cheapest adequate model ([the model rule](/modules-plugable/mind/transform/rules/model-follows-need/model-follows-need.md)). Reuse a suitable reviewer when possible. For an owner-question hand-back, `memar task_get_task_questions_answer_brief` supplies the brief.

Bring choices that still require the owner's authority or preference to the owner. A consequential fact known only to the owner also warrants a question when available evidence and an agent's attempt cannot resolve it and no safe assumption permits progress. State the recommendation, consequences and smallest decision needed. Continue independent work and pause only the affected step. A sub-agent has no human to ask: it states the question in its blocked or approval-required hand-back, and the delegating task handles escalation. Consolidate remaining decisions in the [owner digest](../the-owner-gets-one-digest/the-owner-gets-one-digest.md).

## Why it exists
The owner's attention is the scarcest resource; a question an agent can settle from the documents does not need it.

## How a check would run
A `Decisions needed` line that no agent tried first breaks the rule. Moved on 2026-10-26 from the Memar skill (task 20261026-T120341Z-16244); this repository runs no automatic check of it today.
