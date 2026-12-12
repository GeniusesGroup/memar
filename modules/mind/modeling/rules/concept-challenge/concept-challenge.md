---
Title: "Concept Challenge"
Labels: Draft
Start Date: 2026-11-09
---
# Concept Challenge
A rule held for [Modeling](../../modeling.md), for deciding whether a proposed concept earns an abstraction.

## The rule
- **Keep a proposed concept provisional while testing it.** A proposal is not an established node merely because it appears in a requirement, stakeholder vocabulary, interface, data source, existing schema, or graph. The proposal becomes part of the current model only when its meaning and representational role are justified.
- **Test for an existing equivalent before creating a new concept.** Compare responsibility, meaning, authority, lifecycle, constraints, and relationships. A shared spelling does not prove equivalence, and different names do not prove distinct concerns. If the candidate duplicates an existing concept, connect its usage to the existing owner or explain what independent distinction the new concept contributes.
- **Ask whether the candidate is a concept, a view, a value, a relationship, a classification, or a proposed implementation structure.** Determine whether it has an independent responsibility or whether it is a context-specific projection, derived result, output, attribute, edge, or realization of another concern. A useful view may remain useful without becoming an independent domain abstraction.
- **Name the evidence for independence.** State the responsibility it owns, who depends on it, how it is validated, what rules or constraints apply, which relationships it participates in, what lifecycle or changes it has, and whether it can be changed or replaced without unrelated concerns changing for unrelated reasons. An independent lifecycle or obligation can justify a concept even when it appears in only one context or has no behavior of its own.
- **Use a disappearance test.** Imagine removing the candidate while keeping its neighbors. If the model becomes unclear about a real responsibility, authority, rule, behavior, or lifecycle, identify that lost claim and determine whether the candidate should remain independent. If only a repeated name, display convenience, or derivable value disappears, represent it as a name, relation, attribute, value, or view as its owner requires.
- **Do not let implementation convenience decide the result.** A table, field, class, endpoint, screen, team, or existing service may be evidence, but its existence is not proof of an independent domain concern. Likewise, a convenient shared abstraction is not justified unless the responsibilities it groups are coherent.
- **A candidate that cannot justify its meaning and independent role does not become, or remain, an independent abstraction.** Preserve any useful distinction in the representation that matches its role; do not erase relevant information merely because the candidate is not a node.

## Why it exists
Modeling discovers independent responsibilities rather than preserving every name encountered in a requirement. A requirement's vocabulary may contain genuine domain concepts, provisional labels, outputs, interface controls, and implementation structures in the same sentence. Accepting every term as a node confuses the vocabulary used to describe a problem with the subject's structure; rejecting every term not yet reused or stored loses legitimate concerns. The challenge preserves useful distinctions while requiring evidence for the representation assigned to each one.
