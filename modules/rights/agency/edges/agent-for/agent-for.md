# Agent For (`agent_for`)

## Model
- `(agent: User)-[:agent_for]->(principal: User)` (carries authorizing `Rule_Identifier` and optional `Request_Identifier`)
- `(principal: User)-[:has_agent]->(agent: User)` (atomic reverse edge written in the same graph batch)

## Semantics
- `agent_for` is the single core graph edge of `modules/rights/agency`. It states that `agent` (a person, organization, department, software system, or thing acting as a user) holds delegated authority to act on behalf of `principal` within the boundary defined by `Rule_Identifier`.
- Neither `Agent` nor `Principal` is a separate node type or an independent observer concept; both are relational endpoint positions (`User_Identifier`) on `Agency_Relation`.
- Acceptance, active status, and revocation are governed by the directed graph-edge services (`add-agent-for`, `accept-agent-for`, `end-agent-for`, `get-agent-for`, `list-agent-for`, `list-has-agent`) and recorded as Request history and Status labels rather than duplicated as mutable flags on the edge.
- Specialized legal and organizational agency roles — such as `attorney`, `representative`, and organizational employment representation (`staff`) — are pluggable specializations under `modules-plugable/rights/agency/` rather than additional kernel primitives.

## Policies
- A principal may delegate authority to a department in its organizational chart, an organization, a person (typically in bounded situations), or a thing (as a `User`).
- A user cannot delegate to itself (`Agency_Error_Relation_Self`).
- Sub-delegation (`A -> B -> C`) is permitted only when the authorizing `Rule_Identifier` permits further delegation; it is never granted by default.
- Ending/revoking a delegation terminates the active `agent_for` / `has_agent` authority without erasing historical Request records.
