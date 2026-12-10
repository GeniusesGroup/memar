---
Title: "Hash Table"
Labels: Draft
Start Date: 2026-12-08
---
# Hash Table

## Abstract
A Hash Table is a Computer realization of a finite key-to-value Map. It imports Math `FiniteMap` and adds atomic access, a table-owned hash operation with a Whole result, initialization capacity, and realization-specific iteration. Hash-equivalent keys must receive equal hash values; distinct keys may collide and the realization resolves collisions.

## Explanation
Mathematical put/get/remove/clear, keys, values, and KV traversal are owned by Math Map / FiniteMap. This module owns `HashTable_AtomicAccessor`, Init, and HashTable-specific iteration/iterator faces. Capacity and available cardinality come from Math bounded-finite Container faces, composed directly by Computer_HashTable.
