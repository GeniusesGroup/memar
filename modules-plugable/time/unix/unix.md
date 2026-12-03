---
Title: "Unix Time"
Labels: Draft
Start Date: 2026-12-03
ID: 498976
---
# Unix Time
## Abstract
Unix Time is an optional plug-in for time values relative to the Unix reference epoch.
## Introduction
### Motivation
Systems may need the Unix reference coordinate, while other temporal modules should remain free to use a different Epoch.
## Explanation
### Reference coordinate
The Unix Epoch is 1970-01-01T00:00:00 UTC on the Unix coordinate, which excludes leap seconds. It is the shared reference for cross-process wall-clock creation instants; consumers must map other reference coordinates before comparing them.
### Current source boundary
The Unix time value, Epoch realization, and current-time entry remain migration material. This shared-reference role is therefore not yet enforced by an active Khayyam contract.
