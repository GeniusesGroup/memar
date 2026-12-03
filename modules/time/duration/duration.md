---
Title: "Duration"
Labels: Draft
Start Date: 2026-12-03
ID: 498969
---
# Duration
## Abstract
Duration is the general temporal-span contract. It identifies an elapsed span without selecting the unit used by a particular value.
## Introduction
### Motivation
A shared span concept lets code express elapsed-time meaning without making every consumer choose the same numeric scale.
## Explanation
### General span and unit abstractions
`protocol/duration.kh` owns the common contract. The unit abstractions in this module compose it, so a consumer may depend on the shared temporal-span contract while a realization chooses a unit-specific representation.
### Boundary
Duration names elapsed span. It does not identify a point on a timeline or choose a clock or calendar.
