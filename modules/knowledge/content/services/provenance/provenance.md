---
Title: "Content Service — Provenance"
Start Date: 2026-11-16
Labels: Draft
---
# Content Service — Provenance

## Abstract
Provenance for Model-produced Content attaches **authorship User** and **bag/execution fields** beside that User. It does not mint adaptors (Cursor, CLI, MCP, …) as Users. The service face is [`protocol/provenance.kh`](protocol/provenance.kh); the Python scaffold is [`provenance.py`](provenance.py).

## Model User (family)
The authorship User for a Model family is stable across releases: identity is the product/family (`model:<family>`). **Version is a provenance field**, not a new UserUUID per build. Adaptors are refused as Users.

## Keep fields (minimal)
| Field | Role |
| --- | --- |
| `author` / `user_id` | Model family User (`model:<family>`) |
| `model_version` | Release/build string for that family |
| `bag_content_ids` | Ordered Content ids of the bag that call saw (summary of support; not a second copy of every Text unless measured) |
| `adaptor` | Host path (cursor, cli, …) — execution, not authorship |

Protocol: [`protocol/attachment.kh`](protocol/attachment.kh). Header scaffold: [`provenance.py`](provenance.py). Durable Graph_Store path: [`graph_types.py`](graph_types.py) + [`graph_provenance.py`](graph_provenance.py) (`put_produced_by` / `get_produced_by`) — Content → Model User with Keep fields on the edge.

## What this does not own
- Selecting the bag — Agency.
- Model weights or vendor session APIs — adaptors / AI transform.
