---
Title: "Timing Heap"
Labels: Draft
Start Date: 2026-12-03
ID: 498978
---
# Timing Heap
## Abstract
Timing Heap is a scheduling policy that orders pending timers by their next deadline using a heap.
## Introduction
### Motivation
A scheduler handling future triggers needs to identify which deadline comes next. A heap keeps the earliest pending deadline available for selection while leaving the scheduling policy separate from the meaning of a timer.
## Explanation
### Ordering pending triggers
Each pending timer is ordered by its next deadline. When a timer is added or its deadline changes, the ordering is adjusted so the earliest deadline remains the next one the scheduler can select.
### Boundary
Timing Heap determines how pending triggers are ordered. It does not define what a timer means or how a due trigger is delivered.
