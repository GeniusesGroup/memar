---
Title: "Graph"
Labels: Draft
Start Date: 2026-12-08
---
# Graph

## Abstract
A Graph is a finite directed multigraph: a finite set of Nodes, a finite set of Edges, and an incidence relation associating each Edge with an ordered pair of member Nodes. Distinct Edge identities may share endpoints, and an Edge whose endpoints coincide is a loop.

## Explanation

### Traversal
Graph traversal is a mathematical operation over the graph's finite membership and incidence structure. `VisitOutgoingSlices` enumerates each outgoing Edge incidence from one selected Node. `VisitAllNodesAndSlices` covers every Node and every Edge in the Graph, including disconnected components, visiting each Node and Edge exactly once when the visitor continues throughout. Callback order is unspecified and does not identify the Graph or its members. A visitor may stop early or return an Error; in either case the operation does not claim that the whole Graph was visited.

A traversal strategy such as depth-first or breadth-first order is a choice of enumeration. The coverage contract remains the same across choices. A realization may choose a strategy and representation while preserving that coverage.

### Incidence
Each Edge has one directed source and one directed target. A slice pairs that Edge with its endpoint Nodes. Outgoing traversal at a Node visits its outgoing slices; whole-graph traversal also reaches every disconnected component.
