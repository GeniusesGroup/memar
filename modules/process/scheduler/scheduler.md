---
Title: "Scheduler"
Labels: Draft
Start Date: 2026-09-06
ID: 496869
---
# Scheduler

## Scope and motivation

The [Process concurrency discussion](../process.md#concurrency) describes activities and the questions that precede synchronization. This module owns admission, readiness, selection and assignment of work to available execution capacity. [Synchronization](../sync/sync.md) owns resource coordination and wait lists. A scheduler observes readiness and decides when a suspended unit may receive another assignment.

The framework needs to distinguish an invocation, the capacity that runs it, and the hardware or hosted facility supplying that capacity. A Work_Unit owns its continuation and outcome. A Worker can execute many units over time. One unit can resume on different workers when its requirements permit it. A native unikernel can schedule directly on hardware without introducing a traditional OS process or thread. A hosted implementation can multiplex work over OS threads. Neither model requires a new execution object for each submission.

### Motivation and methodology

Three recurring practices motivated the original scheduling and concurrency analysis.

1. Buffered channels are used as data stores, sometimes with buffers sized into the millions. Their storage and per-element coordination costs can be hidden at the call site. Memory exhaustion can surface far from the decision that allocated the buffer.
2. Creating a thread for every request can produce starvation, tail-latency collapse and unbounded memory consumption under load. Worker pools bound simultaneous capacity and allow reuse.
3. Mapping every logical activity to an OS thread incurs stack, system-call and context-switch costs. Multiplexing many activities over fewer carriers can reduce these costs when the implementation supports suspension. Blocking an entire carrier can still stall unrelated work.

The original analysis was formed alongside [Memory](../../computer/memory/memory.md) and [Networking](../../net/net.md), with inspection of a mainstream language's pre-generics channel implementation and production server experience. The ring-buffer machinery made coordination storage costs visible. These observations motivate the distinction between coordination and retention. They do not establish universal performance ratios. Buffer costs, locality, latency and the right pool size depend on the platform and workload.

### Channels and data

A channel carries occurrences that wake or hand off activities. Where a buffer is provided, size it for coordination timing differences. A capacity of one can absorb a notification arriving before the receiver waits. Data travels through system storage or explicit message structures whose owners define retention, backpressure and observation. Sizing a channel to the expected data backlog hides those requirements in a coordination primitive. A channel can notify a consumer that retained data is available; the consumer rechecks the resource after waking.

### Capacity and pooling

The executing system owns pool size, admission limits and retirement policy. A pool can reuse idle workers and select the most recently idle worker to favor cache locality. A different system can prefer fairness or a different resource topology. The historical [worker pool sketch](workerpool.kh) records LIFO reuse and idle retirement. Its connection closure and hijacking operations remain network responsibilities. The scheduler does not own network connections.

A blocking operation must use a supported suspension mechanism or disclose that it blocks its carrier. Asynchronous completion may occur inline. Blocking behavior, placement and scheduling policy are independent choices. Libraries must account for the execution substrate when performing socket reads, file operations and lock waits.

## Work and registration

[Work_Unit](protocol/work-unit.kh) represents one invocation with its own progress, result and failure. It provides [Importance](protocol/importance.kh), a scheduling policy, a minimum processing duration, and optional deadline and timeout. The owner defines these requirements before registration. A service can itself provide a bound Work_Unit. Each request invocation retains its own progress even when a request object is reused. A service prototype binds the request and, for ingress, the socket before registration. Invoke and HandleIncoming retain their routing responsibilities.

[RegisterWork](protocol/scheduler.kh) validates the requirements against available worker capabilities and the scheduler's configured bounds, atomically claims ownership and queues the unit. It returns the unit's identifier or an error. Registration failure leaves the unit unowned and unqueued. A worker need not be idle for its capabilities to satisfy admission. A placement guarantee must be established by the adapter for the entire live assignment. If it cannot be established, the caller receives a refusal and can choose another approach or propagate the error.

Requirements are fixed for the registration. ConfigureRequirements changes the owner's importance, policy and bounds only while the unit is unregistered. The Python realization accepts an optional weight when configuring an unregistered unit. The scheduler captures values and never rereads mutable deadline, timeout or weight objects as a way to change a queued registration. [UnregisterWork](protocol/scheduler.kh) removes a safely suspended or ready registration only when no worker or device retains access. It invalidates that registration's wakeups and assignments. The owner may register the same unfinished continuation with revised requirements. Its elapsed timeout and progress are preserved. A terminal unit cannot be restarted. Cancellation requests stopping and cleanup; an unconfirmed stop cannot be removed or reassigned.

The scheduler drives selection and dispatch internally. Its queue and claim operations have no public Work_Queue interface. A caller registers work and observes it through services. The caller does not select the next queue entry or invoke a dispatch loop. Queue transitions and exclusive claims are scheduler responsibilities. A unit may have at most one live assignment. A worker slot and an exclusion key may each have at most one live owner.

## Suspension and completion

[Resume](protocol/work-unit.kh) advances a continuation under a single-use [Work_Assignment](protocol/work-assignment.kh). The assignment identifies the unit and worker and carries the granted time budget. A rejected or reused claim does not change the unit. A successful resume returns Ready, Waiting, InFlight, Completed, Cancelled or Failed. Worker failure is distinct from a work failure. If a worker's stop cannot be confirmed, the scheduler retains the claim and quarantines the resource and exclusion key.

A waiting unit exposes a latched [Wait_Condition](protocol/wait-condition.kh). A signal received before registration remains visible. The scheduler checks waiting units even when no work is ready, acknowledges readiness for the current registration and makes the unit eligible again. The resumed work rechecks the resource. A [Work_Unit_Wait](protocol/work-unit-wait.kh) can await a child's confirmed completion, failure or cancellation. The scheduler checks dependency cycles and ordered-key barriers among its registered units. Unknown and cross-scheduler dependencies require external coordination. An indeterminate child does not signal completion.

InFlight means a worker or device still has access to the work or its resources. A completion must match the assignment generation and confirm that access has ended before the claim and key are released. Cancellation and expiry request a stop. They cannot undo effects or establish quiescence. Synchronous nested calls must not wait for a slot held by their parent. A provider may lend a confirmed-quiescent logical slot or refuse the call.

## Workers and placement

[Worker](protocol/worker.kh) reports its [state](protocol/worker-state.kh), exposes execution capabilities and executes an exclusive assignment. Idle, Busy, Unavailable and Quarantined describe availability and safety. Compatibility is checked separately through the work's scheduling policy and worker capabilities. A status observation is not a reservation. The scheduler atomically claims the worker after checking eligibility.

A [CPU_Worker](adapters/cpu-worker.kh) identifies its logical processor. A placement policy can select a logical processor or a worker associated with a physical core. A platform adapter must establish and maintain the requested placement or refuse it. A GPU worker may represent a device or supported device slot. Worker capabilities must establish the requested hardware placement. A hardware reference alone does not prove a placement guarantee. Multiple worker slots may reference the same hardware. Hosted workers may have no hardware reference. Hardware identity belongs to the hardware domain.

[CPU Thread](../../computer/hardware/cpu/thread/protocol/thread.kh) belongs to a [CPU Process](../../computer/hardware/cpu/process/process.kh). CPU context, identity and core migration belong to that domain. A GPU unit need not have a CPU thread. [Operating System → Compute](../../computer/os/os.md#compute-cores-not-threads) describes the host's core-time and address-space guarantees. The historical OS process sketch grouped address space, files, signals, child processes and accounting with a core association. That association can change without changing process identity. OS thread affinity remains a [host-specific sketch](../../computer/os/thread/os-thread-affinity.kh).

The saved instruction and stack pointers expose parts of the CPU context. Complete restoration also requires architecture-specific state. The historical native thread sketch exposes its suspended context and preserves the distinction between allowing and disallowing core migration. It does not select a particular logical processor. The relationship between historical thread priority and work weight remains open.

## Scheduling policy and bounds

[Scheduling_Policy](protocol/scheduling-policy.kh) validates a worker against the unit's requirements. A missing scheduling key imposes no keyed exclusion. Equal keys prevent overlapping live effects even on different workers. A waiting unit releases its key only when quiescent. Without ordered policy another unit may overtake it during a wait. Preserving key order retains registration order across waits, and the scheduler refuses a dependency that would create a key cycle. Choosing the same core alone does not establish exclusion. A key can represent a sender or flow whose packets require serial processing.

Importance supplies Weight. A policy may use weight, deadlines, fairness, locality or other constraints. Weight is a preference unless the policy establishes a stronger guarantee. Consumers can specify placement and ordering requirements without adopting one scheduling algorithm. The scheduler refuses guarantees its resources cannot meet.

[Time_Slice](primitive/time-slice.kh) is a positive budget of monotonic elapsed time for one assignment. [Config_Scheduler_Max_Time_Slice](config/config-scheduler-max-time-slice.kh) bounds the granted budget. A unit's minimum processing duration is a minimum grant, not a promise of CPU time or a hard wall-clock guarantee. Registration refuses a minimum larger than the configured maximum or an incompatible required guarantee. Remaining bounds are checked again at every assignment, including after waits. An insufficient remaining budget produces a work failure. A cooperative worker can exceed its budget until a safe point. A [Preemptive_Worker](protocol/preemptive-worker.kh) must preserve the continuation and suspend supported work within its declared latency. An opaque operation cannot receive a hard suspension guarantee without substrate support.

[Config_Scheduler_Unfinished_Queue_Policy](config/config-scheduler-unfinished-queue-policy.kh) selects the ready queue tail or a separate deferred queue for unfinished runnable work. Waiting work remains on its wait condition. The configured selection policy determines when deferred work is eligible. [Config_Scheduler_Selection_Policy](config/config-scheduler-selection-policy.kh) can select weight-first or arrival-first ordering among eligible units. Configuration is bound when the artifact is compiled. Changing it requires a new artifact. Queue selection and fairness remain system-specific decisions.

A [Deadline](protocol/deadline.kh) is an absolute time point. A [Timeout](protocol/timeout.kh) is elapsed monotonic time from first assignment, including subsequent waits. Either can be unset. The earlier bound limits the next grant. Expiry requests cancellation at a safe point or while observing a wait. A completed result can win a race with expiry after an opaque operation has returned. Expiry cannot undo effects or forcibly interrupt an unsupported worker. Network read and write limits remain in the Network contracts.

## Identity and relationships

[Work_Unit_Identifier](protocol/work-unit-identifier.kh), [Worker_Identifier](protocol/worker-identifier.kh) and [Scheduler_Identifier](protocol/scheduler-identifier.kh) compose the shared Identifier. A view of the same retained subject reuses its identity value. A request-backed unit can carry the request's value when both describe the same retained subject. No reference edge is stored for a view of the same node. Independent invocations need independent identities and can reference the same request. Hardware identifiers can be supplied by the hardware owner or leasing organization. A worker slot distinct from the hardware retains its own identity and references that hardware.

[Work_Unit_Request](edges/work-unit-request/work-unit-request.md) and [Worker_Hardware](edges/worker-hardware/worker-hardware.md) describe optional references. [Work_Assignment_Record](edges/work-assignment-record/work-assignment-record.md) records each claim and confirmed release with timestamps and outcome. [Work_Registration_Record](edges/work-registration-record/work-registration-record.md) records each admission and its end reason, including safe unregistration and confirmed completion. Scheduler-owned records preserve non-derivable history independently of whether a consumer observes it. Foreign identity nodes do not acquire scheduler fields. A consumer can query the scheduler's records when authorized. Retention is owned by the scheduler.

## Observation

Scheduler services expose one work or worker detail by exact identifier and list identifiers by state. Work snapshots include assignment records and the optional request reference. Worker snapshots can expose the optional hardware reference. Lists are scoped to one scheduler and use bounded pages. The maintained state index orders identifiers by registration sequence. A cursor is scoped to the query and index revision. Changed revisions are refused as stale. Management capacity must remain available when the observed scheduler is saturated. Authorization applies to each query. Snapshots describe one observation and do not grant execution rights.

The Python process registry enrolls these four services for the default service scheduler. Observation is denied by default. Application composition supplies a request-scoped authorization capability through `observation_access`. The capability checks each action and request. A remote transport must bind it after authenticating the caller.

## Realization and history

The [coroutine model](https://en.wikipedia.org/wiki/Coroutine) supplies the useful idea of yielding and resuming a continuation. Work_Unit owns that continuation and its result. It may wait for another Work_Unit or an external resource. The scheduler decides when it resumes. Python provides cooperative generator work and cannot forcibly suspend arbitrary Python code. A native CPU or GPU adapter must establish its own completion and placement guarantees. The Python realization binds a [Flow_Context](../control-flow/protocol/flow-context.kh) to each generator and restores that binding on resume. A panic or halt leaving the generator is a confirmed terminal failure. A worker whose stop cannot be confirmed remains indeterminate. Synchronous service admission remains a separate policy for opaque calls whose caller retains its execution context.

The former Async, IsAsync and DoAsync contracts and the parameterless ExecuteAsync sketch did not identify a request, result or resumable handle. A bound Work_Unit now carries the invocation and is registered directly. The former reusable Work_Unit and separate Execution model were replaced by one invocation with its own continuation. Historical Go sketches remain with their corresponding subjects.

The earlier review separated logical thread identity and reusable work from execution. The owner revised that boundary on 2026-12-17. CPU thread and process concepts live under CPU. The review identified per-call binding, device quiescence and observation under saturation as required conditions. Native context switching, hardware placement and platform address-space switching still require platform implementations. Live transport and native guarantees require platform-specific verification.
