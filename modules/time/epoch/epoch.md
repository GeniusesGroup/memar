---
Title: "Epoch"
Labels: Draft
Start Date: 2026-12-03
ID: 498971
---
# Epoch
## Abstract
Epoch is a reference point that identifies a timeline.
## Introduction
### Motivation
Numeric coordinates are interpretable only with a stated reference. Giving that reference its own contract keeps a point's timeline explicit.
## Explanation
### Reference identity
`protocol/epoch.kh` defines Epoch identity and equivalence. Distinct Epoch values may identify distinct reference points; the abstraction does not select a calendar or clock source.
### Domain-selected references
`protocol/dynamic-epoch.kh` names a domain-selected reference event, such as an issue date or first use. The domain determines which event serves as its reference.
