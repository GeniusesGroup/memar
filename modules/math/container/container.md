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
`Container_Accessor` composes `GetElement` (reads the value at a valid position) and `Contain` (tests whether a value occurs at some position). `Container_Assignment` pairs with it and composes `Container_Add` (container-chosen placement), `Container_SetElement`, `Container_SetElements`, `Container_Replace`, and `Container_ReplaceElements` to produce updated Container assignments. `Container_Resizable` exposes `Resizable` and `Resized` capability predicates. These operations are part of the mathematical structure: a container value is the assignment itself.

### Values and finite cardinality
Container_Element names the role of values assigned to positions. Repeated equal values at distinct positions remain distinct occurrences. Empty is the predicate that no position carries an element value.

A finite Container has a finite position domain. NumberOfElement is the cardinality of that domain: it counts positions, regardless of whether their values are equal. Count(element) instead counts the positions whose assigned value equals that element. These measures are distinct. The abstractions `ElementIndex`, `NumberOfElement`, `Container_Element`, `Container`, and `Containers` are realized by the variable roles `element_index`, `number_of_element`, `element`, `container`, and `containers` under `primitive/`.

### Bounds, capacity, and read-only composition
A finite Container may state minimum and maximum cardinality (`Container_Bounds`). Capacity and available cardinality are bounded-finite faces on that same measure; they are not a second Container theory. `READONLY` / `READONLY_Type` compose `Empty`, `Container_Accessor`, and `Container_Bounds` (without `Container_Assignment`) for collections that expose access without assignment.

### Traversal callbacks
`Container_Iterate` and `Container_Traversal` declare the callback and start-index traversal faces used by domains that walk positions. Coverage and order obligations for a given domain remain to be stated with that domain; these faces do not invent a Computer catch-all owner.

### Reuse by mathematical and computer domains
A domain uses Container when its structure has a shape-selected position set with values at those positions. This contract is shared; a realizing domain imports it rather than declaring a second Container identity. Computer memory is not a second theory of positions: it reuses these identities.

Memory is one such reuse. A whole byte-addressed memory is a Container whose positions are addresses and whose elements are bytes; the address is the ElementIndex. A bounded region may select a subset of that domain and use local coordinates with a mapping to absolute addresses. Window overwrite (`Memory_Window_Clear`, `Memory_Window_Delete`), physical layout, allocation and other effects belong to computer memory modules and do not require a duplicate position or cardinality concept.
