---
Title: "Scheduler"
Labels: Draft
Start Date: 2026-09-06
ID: 496869
---
# Scheduler

The Scheduler admits Work_Units, chooses eligible work and assigns it to Workers. A Work_Unit is one invocation with its own progress, continuation and result. Submit it once. A second invocation needs a fresh unit. The Scheduler records its identity and state. A Worker supplies execution capacity. It may represent a CPU core, GPU slot or another supported resource.

## Work and suspension

[Work_Unit](protocol/work-unit.kh) composes Importance and a stable provider-issued identity, unique across schedulers during the provider's identity lifetime. RegisterWithScheduler atomically binds the unit to one scheduler. The scheduler refuses a second submission. Resume advances the unit under a single-use [Work_Assignment](protocol/work-assignment.kh). RunSlice supplies the actual worker's ID. Resume consumes the assignment against both identities. It returns Ready, Waiting, InFlight, Completed, Cancelled or Failed. A rejected assignment returns an error and leaves the unit unchanged. The work owns its result and failure. The scheduler records transitions and exposes observations. A service binds a fresh request and, for ingress, its socket to a Service instance before submission. The registered prototype refuses submission. Invoke and HandleIncoming retain their routing responsibilities. Each call has its own identity even when the same request object is reused. The bound instance retains the request and socket until work ends.

A waiting unit exposes a latched [Wait_Condition](protocol/wait-condition.kh). A signal received before registration remains visible. Reconsideration makes the unit ready once and the resumed work rechecks the resource. A unit can yield while awaiting a child through [Work_Unit_Wait](protocol/work-unit-wait.kh). It becomes ready after the child has confirmed completion, failure or cancellation. The scheduler checks dependency cycles and ordered-key barriers among its registered units. Unknown and cross-scheduler dependencies remain opaque and require external cycle management. Synchronous nested calls must not wait for a slot held by their parent. A provider may lend a confirmed-quiescent slot or refuse the call.

InFlight means a worker or device still has access to the work or its resources. A generation-matched completion must confirm the end of access before the claim and key are released. Cancellation requests a stop. A timeout does not establish that the stop occurred. An uncertain stop leaves the unit indeterminate and quarantines the affected resource and key.

## Workers and policy

[Worker](protocol/worker.kh) describes supported work and runs an exclusive assignment. CPU and GPU adapters can expose different capabilities. A cooperative worker yields at safe points. A [Preemptive_Worker](protocol/preemptive-worker.kh) additionally declares its suspension latency for supported work. No worker promises preemption of an opaque operation it cannot stop.

A [CPU_Worker](adapters/cpu-worker.kh) identifies its logical processor. Logical processors can be compared for membership in the same physical core. A placement policy can select a registered worker for that processor or core. The platform adapter must establish and maintain that placement throughout the assignment, or refuse it. GPU workers may represent devices or supported device slots and have no CPU placement requirement.

SubmitWork uses the scheduler's configured policy. SubmitWithPolicy allows a caller to restrict eligible workers and optionally supply a key. An explicit CPU or GPU placement must be honored or refused. Equal keys prevent overlapping live effects even on different workers. A waiting unit releases its key only when quiescent. Without ordered policy another unit may overtake it during a wait. PreservesKeyOrder retains submission order across waits, and the scheduler refuses a dependency that would create a key cycle. Choosing the same core alone does not establish exclusion.

Importance supplies Weight. A policy may use weight, deadlines, fairness, locality or other constraints. Weight is a preference unless the policy states a stronger guarantee. SubmitBoundedWork captures the supplied deadline and timeout for this invocation. Timeout begins at first assignment and includes waits. Expiry requests cancellation and cannot undo effects.

The Python policy orders ready work by descending weight and preserves submission order for equal weights. A deadline is an absolute timezone-aware time point. A timeout uses monotonic elapsed time. The earlier bound limits the cooperative slice. Completion may win a race with expiry when an opaque operation has already completed.

The Python scheduler accepts an optional selection function over eligible work snapshots and the requesting worker. It may decline a slice or choose an eligible identifier. Assignment still checks placement and key exclusion. Explicit placement requires a registered worker that supports the work. A worker cannot be removed while it has pending explicitly placed work.

A worker pool may reuse idle workers and choose LIFO to favor cache locality. Its size, idle retirement and selection policy are configurable. The [historical pool sketch](workerpool.kh) also contains network-specific connection handling. Connection closure and hijacking remain the network consumer's responsibility.

## Observation

Scheduler services expose one work or worker detail by exact identifier and list identifiers by state. Lists are scoped to one scheduler and use bounded pages. The maintained state index orders IDs by registration sequence. A cursor is scoped to the query and index revision. Changed revisions are refused as stale. Management capacity must remain available when the observed scheduler is saturated. Authorization applies to each query. Snapshots describe one observation and do not grant execution rights. Retention and removal are configured by the owning scheduler.

The Python process registry enrolls these four services for the default service scheduler. Observation is denied by default. Application composition supplies a request-scoped authorization capability through `observation_access`. The capability checks each action and request. A remote transport must bind it after authenticating the caller.

## CPU and synchronization

[CPU Thread](../../computer/hardware/cpu/thread/protocol/thread.kh) belongs to a [CPU Process](../../computer/hardware/cpu/process/process.kh). CPU context, identity and core migration belong to that domain. A GPU work unit need not have a CPU thread. [Synchronization](../sync/sync.md) owns wait-list and resource guarantees.

Channels notify of availability. Data to be conveyed travels in the system's storage or explicit message structures; the channel notifies of its availability. A channel used to hold data is a modeling error when the data needs independent retention. A small signal buffer can absorb coordination timing differences. Pooling can bound capacity and avoid spawning a thread per request. Blocking operations must declare their effect on the carrier and use a supported suspension mechanism where possible.

The original concurrency analysis examined buffered channels, per-request threads and kernel-thread scheduling costs alongside [Memory](../../computer/memory/memory.md) and [Networking](../../net/net.md). Its channel evidence included a mainstream language's pre-generics implementation and production server experience. Buffer costs, latency and cache locality depend on the implementation and workload. Pool size and backpressure belong to the system operating the pool.

## Realization and history

Python provides cooperative generator work and cannot forcibly suspend arbitrary Python code. A native CPU or GPU adapter must establish its own completion and placement guarantees. The former Execution layer was folded into the single-use Work_Unit. Historical Go sketches remain with their corresponding subjects. The prior scheduler concurrency document has been consolidated here.

The former Async, IsAsync and DoAsync contracts and the parameterless ExecuteAsync sketch are retired. They did not identify a request, result or resumable handle. Bind the operation to a Work_Unit and submit it through SubmitWork or SubmitWithPolicy. Blocking remains a property of the operation and does not imply creating a thread.

## Changelog

- 2026-12-17: The earlier review separated logical thread identity and reusable work from execution. The owner revised the boundary. CPU thread and process concepts now live under CPU, and each scheduled invocation is a Work_Unit. Independent review identified per-call binding, device quiescence and observation under saturation as required conditions.

The relationship between historical thread priority and work weight remains open. Native context switching, hardware placement and platform address-space switching require platform implementations. The saved instruction and stack pointers expose part of the processor context. Complete restoration also requires architecture-specific state.

- 2026-12-17: The fresh declaration reviewer approved the CPU placement relation, request-bound work, observation services and optional work dependency wait after the concrete CoreID return and primitive request/response compositions were corrected. The review covers declarations. Native placement and live transport remain unverified.
