---
Title: "Time_Point"
Labels: Draft
Start Date: 2026-12-03
ID: 498970
---
# Time_Point
## Abstract
Time_Point represents a coordinate on a timeline, with its reference Epoch and separate whole-second and within-second coordinates.
## Introduction
### Motivation
A temporal point needs a reference coordinate to be interpreted. Keeping that point contract explicit allows other modules to state which timeline their values use.
## Explanation
### Coordinates and reference
`protocol/time-point.kh` composes observers for Epoch, Second, and NanoInSecond. `PartsInEpoch` expresses a point relative to a requested Epoch as whole seconds and a nanosecond remainder; it does not sample a clock.
### Boundary
Time_Point represents a point. Clock sources and calendar interpretations belong to optional modules.
