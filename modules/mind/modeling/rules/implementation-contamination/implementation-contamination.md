---
Title: "Implementation Contamination"
Labels: Draft
Start Date: 2026-11-09
---
# Implementation Contamination
A rule held for [Modeling](../../modeling.md), for separating the domain model from a technical source.

## The rule
- **For each proposed concept, relationship, boundary, or constraint, identify where the claim came from.** Distinguish evidence about the subject and its responsibilities from a current database table, screen, API shape, framework convention, programming-language feature, or deployment arrangement.
- **Ask whether the element would remain meaningful if the current implementation were replaced.** A database column, endpoint, or screen may be evidence about the current realization; it becomes contamination when its form is treated as proof that the domain contains the same boundary or responsibility.
- **Separate the subject's claim from the implementation decision that expresses it.** Keep the domain responsibility, rule, relationship, and behavior in the model; place storage layout, interface organization, transport shape, and language mechanism with the realization that owns them.
- **Check whether an apparent technical limitation is actually an external constraint on the subject.** If the platform, legal environment, physical resource, or required integration genuinely constrains what the modeled subject can do, retain that constraint with its source and the concern it affects; do not disguise it as an intrinsic domain concept or discard it as mere implementation detail. Use [External Constraint Ownership](../external-constraint-ownership/external-constraint-ownership.md) to place such a constraint.
- **Re-derive the candidate boundary from domain evidence and responsibility after removing implementation assumptions.** Compare the resulting claim with the implementation to identify a mapping or gap; do not reshape the domain model merely to make the current schema, API, interface, or service appear natural.
- **Record uncertainty when available evidence cannot distinguish a domain boundary from an implementation choice.** Keep the candidate provisional until observation, stakeholder evidence, or an explicit constraint resolves it.

## Why it exists
An implementation-shaped model preserves the limits of a current mechanism rather than the responsibilities and relationships of the domain. A storage field can represent one domain fact, several facts, or a derived projection; a screen can assemble independent concerns; and an API can be shaped by transport requirements that do not exist in the subject. The counterfactual replacement test helps reveal these cases without pretending that real platform, physical, legal, or integration constraints never affect the subject.
