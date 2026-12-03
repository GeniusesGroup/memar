---
Title: "Timing Wheel"
Labels: Draft
Start Date: 2026-12-03
ID: 498979
---
# Timing Wheel
## Abstract
Timing Wheel is a plug-in that offers a wheel-based realization of the Timing scheduling contract.
## Introduction
### Motivation
A timing wheel is one scheduling policy. Keeping it as a direct plug-in lets the core Timer contract remain independent of that policy.
## Explanation
### Contract and implementation boundary
`timing-wheel.kh` declares the plug-in capsule and its Timing operation. The algorithm source remains in Go migration blocks; the current Khayyam method declaration has no active scheduling body.
