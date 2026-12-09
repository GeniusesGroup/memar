# Agent For (`agent_for`)

## Model
- `(agent: User)-[:agent_for]->(principal: User)` (carries authorizing `Rule_Identifier` and optional `Request_Identifier`)
- `(principal: User)-[:has_agent]->(agent: User)` (atomic reverse edge written in the same graph batch)

## Semantics
- `agent_for` is the single core graph edge of `modules/rights/agency`. It states that `agent` (a person, organization, department, software system, or thing acting as a user) holds delegated authority to act on behalf of `principal` within the boundary defined by `Rule_Identifier`.
- Neither `Agent` nor `Principal` is a separate node type; both are relational positions occupied by `User` entities.
- Acceptance, active status, and revocation are governed by the lifecycle services (`grant-delegation`, `accept-delegation`, `revoke-delegation`) and recorded as Request history and Status labels rather than duplicated as mutable flags on the edge.
- Specialized legal and organizational agency roles — such as `attorney`, `representative`, and organizational employment representation (`staff`) — are pluggable specializations under `modules-plugable/rights/agency/` rather than additional kernel primitives.

## Policies
- A principal may delegate authority to a department, organization, person, or thing (`User_Identifier`).
- Sub-delegation (`A -> B -> C`) is permitted only when the authorizing `Rule_Identifier` permits further delegation; it is never granted by default.
- Revocation terminates the active `agent_for` authority without erasing historical Request records.
