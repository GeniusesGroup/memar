# Graph Discovery
A rule held for [Modeling](../../modeling.md), for using a graph to discover and refine a model.

## The rule
- **Use graph exploration to discover the model, not merely to visualize a design already decided.** Analyze nodes and edges to expose relationships, dependencies, responsibilities, boundaries, and architectural structures that may not be visible through implementation-oriented perspectives.
- **Treat nodes as concerns, concepts, responsibilities, or capabilities, and edges as relationships that exist between them.** Examine both rather than treating the graph as a collection of isolated structures.
- **Use graph analysis to identify natural boundaries, responsibility clusters, coupling patterns, ownership relationships, dependency directions, and potential architectural abstractions.**
- **Allow the graph to change during modeling.** It is a working discovery tool, not a polished deliverable; an unchanged graph does not show that discovery has been carried out.
- **Do not require one notation for a graph to be read.** What the graph asserts — which concerns are nodes, which relationships are edges, and what each edge claims — remains the same whether it is sketched, tabulated, or written out.
- **Keep questions, assumptions, discussions, and decisions traceable to the modeling task as they evolve.** Record questions, decisions, assumptions, and anticipated work as contents of the task timeline rather than as entries in a document beside the model, according to [No Record Is Written Beside a Document](../../../../../modules-plugable/knowledge/documentation/documentation/rules/no-record-beside-a-document/no-record-beside-a-document.md). A challenge raised about a node or edge can affect interpretation, but it does not become a domain relationship merely because it was discussed while graphing.
- **In a modeling conversation, prioritize discovering better questions over producing more diagrams.** Rapidly adding concepts without questioning them tends to record assumptions rather than discover the domain.

## Why it exists
Graph analysis exposes relations that implementation-oriented views can hide. A graph is not just the final documentation of a model: it provides an environment in which concepts and their connections can be examined and refined together. This distinction parallels exploratory and confirmatory data analysis: the exploratory phase uses flexible tools, while confirmation produces structured, auditable artifacts. Table-driven or schema-driven approaches can leave questions, challenges, and assumptions unexamined.
