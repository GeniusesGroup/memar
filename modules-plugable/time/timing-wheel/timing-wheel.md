---
Title: "Timing Wheel"
Labels: Draft
Start Date: 2026-12-03
ID: 498979
---
# Timing Wheel
## Abstract
Timing Wheel is a scheduling policy that places pending timers into time slots and advances through those slots at a chosen interval.
## Introduction
### Motivation
A scheduler may organize future triggers into recurring time slots instead of ordering every trigger against every other one. This makes a wheel useful when a workload can use a chosen time granularity and bounded scheduling horizon.
## Explanation
### Slot progression
A timer is placed into the slot corresponding to its deadline. As the wheel advances, the scheduler examines the current slot and handles timers whose deadlines have arrived.
### Granularity and horizon
The interval between slots sets the scheduling granularity, while the number of slots sets how far the wheel directly represents future time. Those choices affect timing precision and the amount of storage reserved for the schedule.
### Boundary
Timing Wheel determines how pending triggers are organized and revisited. It does not define what a timer means or how a due trigger is delivered.
