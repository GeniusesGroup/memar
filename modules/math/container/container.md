---
Title: "Container"
Labels: Draft
Start Date: 2026-12-08
---
# Container

## Abstract
A Container is a family of values indexed by a position domain selected by its shape. A shape determines its positions; a value assignment associates an element with each valid position. Positions are members of the selected domain, so they need not be integers or carry a linear order.

## Explanation

### Shape and position
Let a shape be s and its position domain be P(s). A Container value of shape s assigns values to positions in P(s). Shape-relative position is the meaning of ElementIndex: an index identifies a candidate position, and validity is determined by the selected shape. The same index value may be valid for one shape and invalid for another.

A position domain may be an ordinal domain, a product of axis domains, a key set, an address domain, or another mathematical set. For a product domain, the coordinate tuple is one position in the product. Each coordinate belongs to its own axis domain. The Container contract does not impose one universal numeric representation or traversal order.

### Access and assignment
A Container's values are its assignment over the positions selected by its shape. Access and assignment are relative to that domain. A shape-specific structure defines any operation that changes its domain or chooses a new position.

### Values and finite cardinality
Container_Element names the role of values assigned to positions. Repeated equal values at distinct positions remain distinct occurrences. Empty is the predicate that no position carries an element value.

A finite Container has a finite position domain. NumberOfElement is the cardinality of that domain: it counts positions, regardless of whether their values are equal. Count(element) instead counts the positions whose assigned value equals that element. These measures are distinct.

### Bounds, capacity, and read-only composition
A finite Container may state minimum and maximum cardinality (`Container_Bounds`). Capacity and available cardinality are bounded-finite faces on that same measure; they are not a second Container theory. `READONLY` / `READONLY_Type` compose `Empty`, `Container_Accessor`, and `Container_Bounds` (without `Container_Assignment`) for collections that expose access without assignment.

### Traversal callbacks
`Container_Iterate` and `Container_Traversal` declare the callback and start-index traversal faces used by domains that walk positions. Coverage and order obligations for a given domain remain to be stated with that domain; these faces do not invent a Computer catch-all owner.

### Realization
A realizing structure chooses the positions selected by its shape and assigns values at those positions. Its representation may differ while the mathematical position domain and value assignment remain the same.
