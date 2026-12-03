---
Title: "Timing Heap"
Labels: Draft
Start Date: 2026-12-03
ID: 498978
---
# Timing Heap
## Abstract
Timing Heap is a plug-in that offers a heap-based realization of the Timing scheduling contract.
## Introduction
### Motivation
Timer describes a trigger and Timing accepts timers for scheduling without selecting a data structure. A heap policy can therefore remain an optional realization.
## Explanation
### Contract and implementation boundary
`timing-heap.kh` declares the plug-in capsule and its Timing operation. The algorithm source remains in Go migration blocks; the current Khayyam method declaration has no active scheduling body.
