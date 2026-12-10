---
Title: "Array"
Labels: Draft
Start Date: 2026-12-08
---
# Array

## Abstract
An Array is a value assignment over a finite Cartesian product of position domains. Its shape fixes the axes and their position domains; an element position is a tuple with one coordinate from each axis. An Array is a mathematical structure and may be realized by a computer array, nested structure, or another representation.

## Explanation

### Shape and positions
An Array shape consists of an ordered finite family of axes and one finite position domain for each axis. `Array_Shape` exposes the number of axes and the cardinality of each axis through `GetNumberOfAxis` and `GetAxisCardinality`; axis positions use `Sequence_OrdinalIndex`. The position domain of the whole Array is the Cartesian product of those axis domains. A one-axis Array has positions from that axis domain; a multi-axis Array has tuple positions. Each tuple is one instance of the shared, shape-relative ElementIndex concept owned by [Container](../container/container.md). `GetAxisCardinality` fails when its axis position is outside the shape.

### Cardinality
The number of positions is the product of the cardinalities of the axes. A zero-axis shape has one tuple position, the empty tuple. An axis with no positions yields no Array positions. The values assigned to positions do not determine the shape or cardinality.

### Bounded dynamic array
`Array_Dynamic` composes Array with Math `BoundedFiniteContainer` (capacity and available cardinality). It remains one Array identity; bounded growth is not a second Computer Array type.

### Realization
A computer representation may impose layout, allocation, or address choices. Those choices do not change the Array's mathematical identity or its position domain.
