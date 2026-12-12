# Modeling Convergence
A rule held for [Modeling](../../modeling.md), for distinguishing convergence during graph exploration from established model maturity.

## The rule
- **Do not measure model maturity by the number of concepts, concerns, or abstractions.** Maturity emerges when graph exploration repeatedly converges toward the same structural understanding of the domain.
- **Treat the following as possible indicators of increasing maturity, not as proof that a model is mature:** stable responsibility boundaries; clear relationship semantics; reduced conceptual duplication; fewer exceptional behaviors; reduced need for translation layers; reduced synchronization concerns; and consistent Protocol definitions.
- **Treat fewer newly introduced concepts, increasing agreement on meanings, reduced duplicate terminology, fewer exceptional behaviors, and the ability to explain the domain with fewer fundamentals as evidence of early convergence, not proof of maturity.**
- **Distinguish refinement of a boundary's realization from fundamental restructuring that moves the boundary.** Test whether a new requirement can be absorbed within the boundaries as drawn. If it cannot, evaluate the proposed move using [System → When Is a Responsibility Coherent?](../../../system/system.md#when-is-a-responsibility-coherent), against a stated concern: what is expected to vary, for whom, and under which future change.
- **Do not treat a mature model as one that eliminates change.** As understanding improves, implementation details may continue to evolve while the core graph remains relatively stable; the model reduces how often new requirements force fundamental restructuring.
- **Treat a successful session as capable of producing questions, clarified terms, rejected assumptions, refined relationships, or improved boundaries.** It need not produce implementation artifacts.

## Why it exists
Graph stability is retrospective and cannot guide a team's first sessions. Smaller session-level signals can indicate convergence before long-run stability is observable, but they do not prove maturity. A mature model reduces the frequency with which a new requirement forces fundamental restructuring; expected refinement changes how a boundary is realized, while fundamental restructuring moves the boundary. The System responsibility test gives that judgment a stated concern rather than leaving it to intuition.
