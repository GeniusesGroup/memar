---
Title: "Cognitive Memory"
Labels: Draft
Start Date: "2026-12-09"
---
# Cognitive Memory

## Abstract
**Cognitive Memory** is the cognitive process of retaining, indexing, cueing, recalling, and reconsolidating cognitive material across time — encompassing working focus, episodic traces, consolidated semantic claims, and procedural skills as relations over Memar's Graph and Content store.

## Explanation

### Boundary Against Computer Memory and Content Storage
- [`modules/computer/memory/`](../../computer/memory/memory.md) owns physical and computational retention (bounded capacity holding bytes across volatility/latency tiers).
- [`modules/knowledge/content/`](../../knowledge/content/content.md) owns durable addressed artifacts.
- **Cognitive Memory** (`modules/mind/memory/`) owns the *cognitive* operations over those artifacts: cue-driven recall ([`Recall_By_Cue`](services/recall-by-cue/protocol/recall-by-cue.kh)) returning candidate identities to [Attention](../attention/attention.md) and [Decision Making](../decision_making/decision_making.md), and explicit consolidation of verified episodes ([`Consolidate_Episode`](services/consolidate-episode/protocol/consolidate-episode.kh)) into inspectable Graph structure.
