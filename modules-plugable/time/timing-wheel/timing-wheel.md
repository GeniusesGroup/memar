---
Title: "Timing Wheel"
Labels: Draft
Start Date: 2026-12-03
ID: 498979
---
# Timing Wheel
## Abstract
Timing Wheel organizes pending timer triggers into cyclic time slots and advances through them at a chosen interval.
## Introduction
### Motivation
A scheduler can group pending triggers by time slot when the workload can use a chosen granularity and bounded horizon. This lets the scheduler advance through nearby deadlines without ordering every pending trigger against every other one.
## Explanation
### Slot progression
A pending trigger is placed in the slot corresponding to its deadline. As time advances, the wheel visits each slot and handles the triggers assigned to it.
### Granularity and horizon
The interval between slots sets the scheduling granularity, while the number of slots bounds the future interval directly represented by the wheel. These choices affect timing precision and reserved storage.
### Timer integration
The wheel determines when pending triggers are revisited. A Timer realization can use that schedule to deliver its trigger and, for repeating timers, arrange its next occurrence.
