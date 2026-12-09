---
Title: "Perception"
Labels: Draft
Start Date: "2026-12-09"
---
# Perception

## Abstract
**Perception** is the cognitive process that observes raw external signals or typed artifacts (text, source ASTs, images, audio streams, sensor readings) and projects them into structured cognitive material while explicitly recording what the observer lens structurally omitted ([System -> Structural Abstraction](../system/system.md)).

## Explanation

### Why Perception Is Separate From Reasoning
A compact cognitive foundation does not bake raw pixel, waveform, or carrier parsers into its reasoning weights. Perception transduces modality-specific artifacts into typed [`Percept`](protocol/percept.kh) representations (Content identities, observed Labels, and recorded omission bounds) through [`Perceive`](services/perceive/protocol/perceive.kh) before [Attention](../attention/attention.md), [Decision Making](../decision_making/decision_making.md), and stateless [Reasoning](../reasoning/reasoning.md) run.
