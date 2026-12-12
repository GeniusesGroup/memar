# Code and Policy Separation in a Model
A rule held for [Modeling](../../modeling.md), for modeling fixed structure and conditional policy as distinct concerns.

## The rule
- **Use Code to state what kinds of things and connections can exist at all:** node types, edge types, and their mandatory relationships.
- **Use a Rule to state under what conditions a given instance of that structure is valid, required, or triggered.** A domain's conditions may differ even when its graph shape does not.
- **Represent a Rule as a first-class node in the graph and connect it by an edge to the Code element — node type, edge type, or specific instance — that it governs.** A query such as “which entities are subject to Rule X?” must be answerable by traversing the model rather than by reading application code.
- **Do not embed the Rule as a hardcoded conditional in application code or as external, non-graph configuration.**
- **Keep evaluation separate from structural modeling.** A rule-engine component may read Rule nodes and evaluate them at runtime; the engine is an interpreter, not part of the structural model, and is justified only after the responsibility is modeled.
- **Keep the graph-model and module lenses of Rule consistent without treating them as two concepts.** The graph lens owes the Rule its own addressable identity and named edges into the model. The module lens owes it a stated boundary and attachment across an explicit relationship rather than through a host's essential identity. The concept itself is defined in [Rule](../../../../process/rule/rule.md#one-concept-two-lenses); the module treatment belongs to [Modularity](../../../../knowledge/modularity/modularity.md).

## Why it exists
Domains can have structurally identical graphs but different conditions. A trip's price depends on traffic level and time window even though the purchase relation remains the same; tax obligation depends on jurisdiction and self-declaration although invoice relations remain structurally similar; staff membership may have different prerequisites without changing the edge. Separating Code from Rule keeps the graph's stable shape distinct from contextual conditions. This parallels the legal distinction between statute and regulation and business rule engines or policy-as-code systems, while Memar represents rules as first-class nodes in the same graph as the data they govern.
