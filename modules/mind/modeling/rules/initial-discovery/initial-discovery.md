---
Title: "Initial Discovery"
Labels: Draft
Start Date: 2026-11-09
---
# Initial Discovery
A rule held for [Modeling](../../modeling.md), for beginning from an unstructured requirement.

## The rule
- **Start from the question the model is intended to answer, not from a list of nouns in the request.** State what must be understood, decided, predicted, communicated, or changed, for whom, and in what context. When the request has no clear purpose, ask for or record that uncertainty before treating a candidate boundary as settled. These questions are an entry point for discovery, not a universal checklist or a gate that must be exhausted before modeling can proceed.
- **Before proposing a node, identify the information the question requires.** Ask what is observed, reported, measured, or otherwise acquired; what is produced by calculation, comparison, aggregation, or inference; and what evidence supports each distinction. A named field or output may be source evidence, a derived value, or a contextual view, and those roles have different consequences for the model.
- **For each candidate, identify who needs it and what responsibility it implies.** Ask who creates, changes, validates, interprets, owns, or relies on it; what rules or constraints apply; what lifecycle it follows; and whether those obligations can change independently of nearby concerns. An answer that only repeats the requested noun does not establish a responsibility.
- **Search for existing equivalents and neighboring concerns before adding a node.** Compare meanings, responsibility, authority, and lifecycle rather than spelling alone. Determine whether the candidate is already represented by a concept, whether it is an output or view of another concern, or whether the existing model has a genuine gap.
- **Identify relationships before drawing boundaries in isolation.** Ask which concepts depend on the candidate, what it depends on, which direction a claim runs, who owns either end, what multiplicity or lifecycle is implied, and what behavior follows from the relation. The relationship may reveal a boundary that the initial wording concealed.
- **Treat the requirement's wording as evidence to investigate, not an authoritative boundary.** Stakeholder language, UI fields, organizational ownership, data tables, and existing code may reveal how a concern is currently expressed; none alone settles the domain model.
- **Keep every proposed concept and relationship provisional until its responsibility, equivalents, relationships, evidence, and behavioral consequences have been examined.** Revise the candidate when new observations contradict its assumed boundary; record the assumption or question on the Task while it remains unresolved.

## Why it exists
A modeler needs an entry point when the request, interview, observed System, or set of existing artifacts is too unstructured to model directly. Starting with the requested nouns tends to reproduce the first available vocabulary—often a screen, database table, team division, or implementation object—as if it were the domain's own boundary. Beginning instead with the question, evidence, responsibility, and relations gives the modeler a testable reason to propose each concept while keeping early candidates open to correction.
