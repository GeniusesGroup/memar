# External Constraint Ownership
A rule held for [Modeling](../../modeling.md), for locating a constraint with the concern that imposes it.

## The rule
- **When a requirement limits the use of resources and the limitation originates outside a resource, model the constraint as a relationship owned by the constraining concern.** Do not duplicate the constraint as fields on every resource it affects.
- **Keep the constraining concern's state with that concern:** what it targets, how much of its demand has been realized against the resources it observes, and what remains.
- **Treat a constrained resource as a place where the constraint may become effective, not as the owner of the constraint's bookkeeping.**
- **Resolve a target at the level where the constraint originates.** A constraint may target a person or organization one level above the particular account or resource at which it will later be realized. Do not bind it early to an as-yet-unknown lower-level resource.
- **Before storing a resource-visible value that appears derivable, ask whether it is the evaluation result of external constraints and rules active against that resource.** A local cached field does not reproduce such a value unless it accounts for those outside concerns.
- **Where the constraint has an independent responsibility, represent it as an independently modeled concern, often a pluggable Module attaching to the affected concept, rather than adding fields or branches to that concept.**

## Why it exists
Duplicating one limitation as separate copies across many resources makes the aggregate effect of the original constraint unreadable. Adding, removing, or retargeting a resource then forces edits everywhere except in the concern that actually imposed the limitation. A visible value can be the evaluation result of external constraints, rather than a cache derivable from facts held by the resource itself; storing it as another local field can therefore reproduce neither the source nor the evaluation. The distinction between a resource and its constraining concern is the same responsibility-boundary question addressed by [System → When Is a Responsibility Coherent?](../../../system/system.md#when-is-a-responsibility-coherent).
