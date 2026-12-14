# Service-service relation

## Model

- Candidate (unconfirmed): `(service)-[:depend_on]->(service)` — label `DependOn` from the source.

## Policies (rules)

- One service requires another; no further semantics recorded.

## Placement

- **Core `service` keeps the structural service-to-service dependency as an Identifier-reference edge.** No embedded types across domains (reference-by-Identifier rule in [bookkeeping](../../../../economics/account/edges/bookkeeping/bookkeeping.md)); label-only dependency is structure, not processing — no module (edge vs module).
- If dependency processing appears (call orchestration, health propagation), the complete capability (edge + processing together) is a pluggable candidate at the service entry point — decided only then.
