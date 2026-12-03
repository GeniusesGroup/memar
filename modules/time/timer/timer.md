---
Title: "Timer"
Labels: Draft
Start Date: 2026-12-02
ID: "498950"
---
# Timer
## Abstract
Timer describes a trigger scheduled after a Duration and the Time_Point associated with that trigger.

## Introduction
### Motivation
A point or span can be measured without a scheduler, yet a system may need to arrange a trigger from those values. Keeping that capability in Timer lets other temporal contracts remain independent of how an event is scheduled.

## Explanation
### Timer and temporal values
Timer accepts a Duration when starting or resetting, and reports its scheduled Time_Point through its contract. The point's reference timeline and the span's meaning remain owned by their respective temporal contracts.

### Trigger and waiting
Timer describes a trigger that a listener can observe. An execution mechanism may wait for this trigger; that waiting operation remains part of the execution model.

### Scheduling policy
The Timing contract accepts a Timer for scheduling. A concrete policy that realizes Timing determines how it organizes timers; the Timer contract itself names no algorithm.
