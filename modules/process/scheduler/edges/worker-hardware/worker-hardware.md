# Worker Hardware

A reference from a worker slot to its hardware resource. Each slot references at most one resource; multiple slots may reference the same hardware. Hosted or virtual workers may have no hardware reference. Hardware owns its identifier. When a worker is a view of the same retained hardware subject, it reuses that identity value and no reference edge is stored.

## Model

Worker → Hardware

The edge refers to the endpoint identities and never writes scheduler history into a foreign identity node.
