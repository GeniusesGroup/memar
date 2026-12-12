---
Title: "Model Completeness"
Labels: Draft
Start Date: 2026-11-09
---
# Model Completeness
A rule held for [Modeling](../../modeling.md), for testing whether a graph covers its requirement.

## The rule
- **State the model's purpose and the questions it is intended to answer before calling it complete.** If the purpose or audience is unclear, record that limitation; completeness cannot be judged against an unstated use.
- **Map each intended question to the concepts, relationships, and evidence through which the model answers it.** A list of nodes alone is not coverage: a question may depend on direction, ownership, conditions, timing, constraints, or behavior carried by an edge or process.
- **For every candidate concept, ask what question or responsibility it serves and whether another modeled element already carries that claim.** Mark concepts with no visible role for investigation, but do not delete them solely because one question does not use them; another declared purpose may depend on them.
- **For every requirement-implied relationship, check whether the model states the relevant source, target, direction, meaning, and conditions.** If the requirement describes interaction, do not claim coverage from the presence of its endpoint concepts while leaving their relationship unstated.
- **Check that the model's claims can be followed without inventing missing context.** Where an answer depends on a boundary, unit, time basis, authority, assumption, or external constraint, make that dependency visible or state that the current model cannot answer the question.
- **Record what remains unanswered and why.** Distinguish an intentional omission outside the model's purpose from a gap that blocks a required answer; identify the evidence or decision needed to close the latter.
- **Report completeness relative to the stated questions, not as an absolute property of the model.** New purposes, observations, requirements, or changed boundaries require the coverage check to be repeated.

## Why it exists
Completeness is a claim about the model's ability to answer the domain questions it was made to serve, not its amount of detail. A model can contain many nodes and still fail to express the relationship, condition, evidence, or boundary on which an answer depends. Conversely, details unrelated to the stated purpose do not make a model more complete. Mapping intended questions to the model's actual claims makes omissions visible without treating any model as an exhaustive copy of reality.
