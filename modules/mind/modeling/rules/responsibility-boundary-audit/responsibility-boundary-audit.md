---
Title: "Responsibility Boundary Audit"
Labels: Draft
Start Date: 2026-11-09
---
# Responsibility Boundary Audit
A rule held for [Modeling](../../modeling.md), for detecting mixed responsibilities.

## The rule
- **Treat a name joined by “and” or “or,” a candidate with unrelated relationships, a change request spanning several topics, or a definition that needs several unrelated clauses as a signal to audit its responsibility.** Wording is evidence to investigate, not proof that the candidate is mixed.
- **List the behaviors, decisions, information, constraints, and relationships assigned to the candidate.** For each, identify who depends on it, who has authority to change or validate it, and which events or conditions cause it to change.
- **Test whether the listed claims share one boundary and change for coherent reasons.** A combined name is justified when the claims express one responsibility even if several words are needed to describe it. Separate them when one responsibility can change, be governed, validated, replaced, or understood independently of the others without violating the subject's meaning.
- **If the responsibilities are independent, model each as its own concept and make their actual relationship explicit.** Do not preserve an artificial parent solely because one use case, interface, team, or data structure assembles them.
- **If the candidate is only an assembly needed by a particular use case, represent that role as a composition of the independently responsible concepts.** Keep use-case-specific behavior and validation with the concern or Rule that owns them rather than assigning it to every assembled concept.
- **Check the proposed decomposition against evidence from the subject and existing neighboring concepts.** Do not split a concept only because the implementation has separate files or merge concepts only because one implementation stores them together.
- **When evidence does not settle whether a boundary is independent, preserve the alternative readings and record the question instead of presenting the split or merge as established.**

## Why it exists
A node represents one coherent idea. Combining unrelated responsibilities hides the boundary a model exists to discover, but dividing one coherent responsibility because its name is compound invents boundaries the subject may not have. The audit therefore tests who owns the claims and how they change, rather than treating grammar or implementation structure as the answer.
