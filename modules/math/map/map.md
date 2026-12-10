---
Title: "Map"
Labels: Draft
Start Date: 2026-12-08
---
# Map

## Abstract
A Map is a function from a key domain to a value domain, represented by its defined key-value pairs. Each key has at most one associated value. A finite Map has a finite key domain; its cardinality counts defined keys, regardless of repeated values.

## Explanation

### Keys and positions
A key is a member of the Map's key domain and serves as a position for its associated value. Keys may have any mathematical structure that distinguishes the domain's members. A Map key is not inherently a sequence ordinal or a memory address, though an address or ordinal may be used as a key when that is the chosen domain.

### Operations
Lookup observes the value associated with a key. Put returns a Map in which that key is associated with the given value, replacing any previous association. Remove returns a Map in which that key is undefined. Clear returns a Map with no defined keys. `Map_Keys`, `Map_Values`, and `Map_Iteration` expose key/value enumeration faces. A finite Map with bounds is `FiniteMap`.

### Operations note
For a finite Map, key enumeration contains every defined key exactly once. Value enumeration contains one value for each defined key, preserving multiplicity when distinct keys map to equal values. Pair traversal visits every defined key-value association exactly once. Each enumeration may choose its own order; Map identity supplies no canonical ordering, and independently produced key and value arrays need not align position by position.

### Realization
A computer realization may use hashing, ordering, trees, or another representation, including in-place mutation of a stored table. Those mechanisms do not redefine the mathematical Map.
