---
Title: "Content Edge — Preparation"
Start Date: 2026-11-16
Labels: Draft
---
# Content Edge — Preparation

## Abstract
A **preparation** is a non-Content artifact derived from one Content (normalized text, token ids, …) and attached by the `has_preparation` edge. It does not mint a second Content identity. When the source Content's bytes change, preparations keyed by source hash are invalid. Vendor prompt-cache blobs are adaptor concerns, not Content identities and not this edge's subject.

## Model
- One Content may have many preparations; each preparation names exactly one Content and a `prepared_from` hash of that Content's source.
- Preparation bodies are not Contents: Agency and AI may put *references* to preparations in a bag via edges; they do not treat the artifact as bag Content.
- Invalidation follows hash mismatch; replacement is a new preparation, not an edit of the old artifact's meaning-as-Content (there is none).

## Realization
Protocol: [`protocol/has_preparation.kh`](protocol/has_preparation.kh), [`protocol/preparation_artifact.kh`](protocol/preparation_artifact.kh). In-memory scaffold: [`../../services/prepare/`](../../services/prepare/prepare.py). Durable Graph_Store path: [`graph_types.py`](graph_types.py) + [`graph_preparation.py`](graph_preparation.py) (`put_has_preparation` / `list_has_preparation`), same uuid5 relation/field pattern as Timeline.

## What this does not own
- Choosing which preparations enter an Agency bag — Agency.
- Model weights or adaptor caches — AI adaptors.
