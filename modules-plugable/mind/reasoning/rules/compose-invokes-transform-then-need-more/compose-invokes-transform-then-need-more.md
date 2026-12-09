---
Title: "Compose Invokes Transform Then Need-More"
Labels: Draft
Start Date: 2026-11-16
---
# Compose Invokes Transform Then Need-More
A rule of this repository, held for Agency. Owner correction path from redesign hub `20261116-T070005Z-21344` and research on compose-over-dump / bag-grounding.

## The rule
- **Agency selects the bag; AI only transforms it.** `step_compose` (or the current compose face) builds the ordered Content bag. `AI.transform` returns output Contents and relating edges. Agency never asks the Model to invent missing bag members as chat refusal.
- **Need-more is expanded by Agency.** When an output Content is need-more shaped, Agency reads the missing asks, adds Contents, and re-invokes transform. The loop is Agency's (`transform_loop`); AI stays stateless across turns.
- **One giant normative dump is refused as either startup context or the step bag.** Task init may print a bounded index of Normative References (paths and headings), not all referenced bodies. The worker searches for and reads only the sections the current step needs; the Model's bag stays slim (plan, rules, services, refs the step needs).
- **Multi-ask on one datum is one bag.** Several ask Contents may share one media/data Content; Agency composes them together and expects several outs (or partial need-more) from one transform — not one product call per ask as the model.

## Why it exists
Research children showed iterative compose scales where dumping context plateaus; queue implement left compose and transform as pieces without a closed loop. Without this rule each agent re-invents whether AI or Agency owns expansion.

## Keep it or drop it
An organization may keep a single-shot Model call with no need-more loop and remain outside this rule's obligation; Memar's AI contract then does not hold for that path.

## What this rule does not claim
- It does not name the Model adaptor or the durable graph store for edges.
- It does not replace bag-discipline eval; measurement stays with `bag_discipline_eval`.
