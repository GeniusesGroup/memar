---
Title: "Scheduling and Concurrency"
Labels: Draft
Start Date: 2026-09-06
ID: 496869
---
# Scheduling and Concurrency

## Abstract
This document states how the scheduler supports concurrency at the framework level. [Process → Concurrency](../process.md#concurrency) defines the relationship among activities and the questions that precede synchronization. This document covers the execution substrate and its relationship to [Synchronization](../sync/sync.md). Signaling and data transport have distinct responsibilities.

## Introduction

### Motivation
The ecosystem's most-loved concurrency features are pleasant to *start* with and silent about *correct* use. Three specific patterns recur:

1. **Buffered channels carrying data.** A channel is used as a bounded data structure — buffers sized into the millions — and the failure arrives as apparent memory exhaustion, because the buffer's cost was invisible at the call site. A channel's internal buffer is a fixed-capacity ring with expensive per-element machinery; it is built for coordination, not for storing data.
2. **Thread-per-request at scale.** Per-request execution units spawned without a pool produce starvation under load (tens of thousands of in-flight units, tail latency collapse) — the well-understood reason high-performance servers use worker pools, rediscovered by each generation of applications the hard way.
3. **Kernel-space threading as the default substrate.** Systems that map every logical activity onto an OS thread inherit the kernel scheduler's costs (context switches, stack sizes, syscalls) for concurrency that is entirely logical; user-space threading — multiplexing many logical activities onto few kernel threads — is the entire point of the modern runtime designs, and treating it as optional re-pays the cost it exists to remove.

### Methodology
Positions were formed alongside [Memory](../../computer/memory/memory.md) and [Networking](../../net/net.md)'s position on the traditional network stack, checked against a mainstream language's channel implementation source (read through its pre-generics era, where the ring-buffer machinery was directly visible) and against production-scale server experience. The concept-level treatment in [process.md](../../process/process.md) is treated as given here; this document adds only what a framework must realize and constrain.

## Explanation

### The execution substrate
The scheduler assigns executions to Workers. A Worker can run different executions over time, and an execution may resume on another Worker. Hosted implementations can multiplex work over kernel threads. A native unikernel need not provide an OS thread layer. The substrate accounts for blocking, continuation storage and scheduling. Hardware logical processors supply capacity without defining the identity of a Worker or execution. Where a logical Thread is used, its identity follows the continuation across slices and is captured when a race event occurs.

The requirement binds the framework's own libraries: an operation that would block a kernel thread (a socket read, a file operation, a lock wait) is either realized through the substrate's suspension mechanism or explicitly documented as substrate-hostile. A library that silently blocks its carrier can degrade the whole system while appearing locally correct. Asynchronous completion may occur inline and does not imply a dedicated thread.

### Channels are signals, not stores
The channel primitive Memar exposes follows the coordination contract: a channel carries *signals* — occurrences that wake or hand off another activity. Its rules:

- A channel's buffer, where one exists, is sized for coordination tolerances (typically small; the common correct size is one), never for data retention.
- Data to be conveyed travels in the system's storage or explicit message structures; the channel notifies of its availability.
- A channel used to hold data — sized to the expected backlog — is a modeling error this framework treats as a defect, because the data's real requirements (persistence, observability, backpressure policy) are exactly the ones the channel cannot answer.

This rule is deliberately stricter than the ecosystem's, where buffered channels-as-queues are idiomatic; the rationale is the evidence above (invisible memory cost, no backpressure semantics, no observability) plus the storage-layer principle that data with retention requirements belongs to the components that own those requirements.

### Execution capacity and pooling
A system may create an execution per request while drawing capacity from its worker pool, sized by the system's own configuration ([Process → Requests, Cancellation, and Timeout](../../process/process.md#requests-cancellation-and-timeout)'s budget rule applies: pool sizing is configuration owned by the executing system, not a per-request decision). The per-request-spawn pattern's failure mode (starvation, tail latency, unbounded memory under load) is why every mature server runtime converged on pools; the framework makes the converged answer the default rather than leaving each application to rediscover it.

Historical motivation included inspection of a mainstream language's pre-generics channel implementation and production experience with worker pools. These examples do not establish universal performance guarantees. A pool limits concurrent capacity; its size and behavior require system-specific evidence.
