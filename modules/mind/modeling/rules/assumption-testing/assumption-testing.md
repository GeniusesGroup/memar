---
Title: "Assumption Testing"
Labels: Draft
Start Date: 2026-11-09
---
# Assumption Testing
A rule held for [Modeling](../../modeling.md), applying to stakeholder assertions and existing-model claims.

## The rule
- **Treat a claimed need, existing node, edge, label, boundary, or stakeholder explanation as a claim to examine, not an established fact merely because it was stated or already appears in the model.** Repetition and implementation history do not provide independent evidence.
- **Record who made the claim, what observation or decision supports it, which part of the current model depends on it, and what would follow if it were false.** Keep an observation, an obligation, a preference, an interpretation, and a hypothesis distinct; they are different kinds of evidence and warrant different conclusions.
- **For a proposed concept, compare it with the closest existing concept.** Ask what responsibility or semantic distinction it contributes, who owns it, how it differs in meaning, authority, rules, relationships, or lifecycle, and whether the difference belongs to the domain or only to presentation or implementation.
- **For an existing concept or relationship, test its continued fit.** Ask what evidence would contradict its boundary, whether the subject still exhibits the claimed behavior, whether its edges still represent the observed relation, and whether new requirements have exposed an assumption that was previously hidden.
- **State a test or observation that could strengthen or weaken each material assumption.** Where direct observation is unavailable, state the proxy evidence, its limitations, and the degree of uncertainty; do not convert lack of contradiction into proof.
- **Do not remove useful information merely because an assumption is rejected.** Preserve the observation or requirement and represent it according to its role—as evidence, a question, a constraint, a provisional concept, or a contextual view—while withdrawing only the unsupported model claim.
- **Keep an assumption provisional until its evidence is reviewed or an authorized decision explicitly accepts the uncertainty.** Record material assumptions and their consequences on the modeling Task so later evidence can revise the affected claim.

## Why it exists
Recording assumptions as requirements reproduces an untested model instead of discovering the domain. The same unsupported premise can persist unnoticed in both a new proposal and a familiar existing node, especially when it has already been copied into interfaces, data structures, or procedures. Stating its source, consequences, and possible counter-evidence gives later observations a clear target and lets the model change without erasing the evidence that led to the earlier belief.
