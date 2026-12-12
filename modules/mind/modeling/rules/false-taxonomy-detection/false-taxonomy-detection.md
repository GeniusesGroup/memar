# False Taxonomy Detection
A rule held for [Modeling](../../modeling.md), for distinguishing a useful classification from the structure of the model.

## The rule
- **Treat a classification as a false taxonomy when it is useful for a local purpose but is mistaken for the structure of what it divides.** “False” does not mean the classes are unreal or useless. The failure occurs when the classification hides relationships across class boundaries or prevents knowledge from flowing across them.
- **Check whether a new term is being mistaken for a new concept, a projection is being read as structure, or a scope convention is being read as a boundary of relevance.**
- **When classes are compositions of finer components, check whether those components recur across several classes.** If they do, do not credit each shared component to just one class; doing so implies that other classes may do without it and forces later analyses to re-derive components the taxonomy filed elsewhere.
- **Model the recurring components and the rules by which they combine.** Keep class names as handles for recognizable compositions, translation, and reference to a body of literature, not as the fundamental division on which the model is built.
- **Complete a class's classification claim by stating which components it carries and which components it shares with its sibling classes.** A label that cannot state those facts has not completed its classification account.
- **Do not let a local category determine who may reason about a concern.** For example, Frontend and Backend may classify skills, but they do not imply that modeling belongs to only one side.
- **Keep the full treatment of a particular instance in the document that owns that concept.** This rule governs the cross-domain detection pattern, not every taxonomy used by a particular domain.

## Why it exists
A taxonomy can be useful for retrieval, translation, local organization, or pointing at a literature while still concealing what its members share. When shared components are assigned to a single class, the other classes become imprecise and the same component is silently reconstructed each time a sibling is considered. Recurrence of components across classes is evidence that the classes are compositions rather than the units of the model.
