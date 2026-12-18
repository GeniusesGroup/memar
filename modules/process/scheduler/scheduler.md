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

[Work_Unit](protocol/work-unit.kh) owns one continuation and its outcome. It declares its importance, scheduling requirements and minimum processing duration. Optional deadline and timeout describe the work's own bounds. Requirements remain fixed while registered. A changed scheduling requirement calls for a new work unit or safe removal followed by owner-controlled registration.

[RegisterWork](protocol/scheduler.kh) admits and queues a unit after validating compatible capacity and the configured time target. It returns the work identifier or an error without leaving ownership on refusal. A busy compatible worker can satisfy admission. A platform adapter establishes any placement guarantee for the whole live access period.

[UpdateWork](protocol/scheduler.kh) is the registered work unit's notification that its observable state or retained facts changed. Registration binds a private update route to that Scheduler and Work_Unit. The scheduler verifies the same unit is still registered, reads its current observer contracts, and reconciles its indexes. Notifications are level-triggered and may coalesce because the Work_Unit holds current facts. Every successful state or fact mutation must issue an update after releasing the Work_Unit lock. A later update serializes behind an earlier reconciliation and reads the newest values.

[UnregisterWork](protocol/scheduler.kh) removes a queued or safely waiting unit when no worker or device retains access. It refuses active and uncertain work. A successful removal requires the Work_Unit owner to cancel and drain external producers that could still assign state or request UpdateWork. Removal leaves the continuation with its owner. Re-registration is a new registration interval and checks the current state.

The scheduler drives selection and dispatch internally. It never interrupts work because a caller changed their mind. The work owner can convey changed intent through a channel or another resource it owns. Work checks that intent at its own safe points and decides how to finish. Deadline and timeout do not authorize interruption. Close stops admission and leaves live access intact.

A Service is a reusable callable offer. The consuming runtime binds each invocation to work. [sRPC incoming calls](../../net/srpc/protocol/incoming-call.kh) own their incoming socket binding and call identity. Local invocation can use a bound callable without a network transport. Each independent invocation has its own progress and identity even when the request object is reused. Delegation from HandleIncoming to Invoke for the same invocation does not create another unit.

## Suspension and completion

Work_Unit composes Observer_Work_State and Assigner_Work_State. Execute receives the Worker that advances its continuation and returns Error. Worker.Dispatch receives the Work_Unit and returns Error. The Work_Unit owns its state, execution result and work-specific facts. It calls Scheduler.UpdateWork after a state or fact change. The scheduler reads the current state from the Work_Unit instead of taking a second state result from Execute.

Assigner_Work_State is inherited by Work_Unit, so an event owner assigns Ready on that Work_Unit. For a Waiting unit, a notification can make it Ready. The resumed continuation rechecks the resource before using it, so a delayed duplicate within the same registration can only cause a spurious turn. A successful UnregisterWork requires the owner to cancel and drain producers before the same unit can begin a later registration.

A producer must arrange the subscription and resource check without losing a signal. A latched channel or an atomic subscribe-and-check operation can do this. A dependency on another unit can be expressed by its owner notifying after confirmed completion. Dependency cycles across activities or schedulers remain the owner's responsibility.

InFlight means a worker or device still has access to the work or its resources. UpdateWork reports changed facts, but it does not prove that the worker or device released access. Work_Unit may assign Ready from InFlight only after its retained Worker reports Idle. That Worker status means its adapter confirmed physical release for the active dispatch. The scheduler verifies the current worker claim and status before reusing it. An uncertain stop quarantines the worker and keeps its execution interval open. Timeout, shutdown and caller disinterest cannot establish release.

## Workers and placement

[Worker](protocol/worker.kh) reports its [state](protocol/worker-state.kh) and executes a Work_Unit under the scheduler's internal authority. ValidateWork checks the worker's capability without reserving capacity. The scheduler claims compatible capacity before dispatch. Placement is established by the worker and its platform adapter for the entire live access interval. A status observation is not a reservation.

A [CPU_Worker](adapters/cpu-worker.kh) identifies its logical processor. GPU and hosted adapters can represent other capacity. The runtime chooses the worker topology and placement policy. Work_Unit has no hardware identifier. A platform adapter must establish placement or refuse it. A hardware reference alone does not prove a placement guarantee. Multiple worker slots may reference the same hardware.

[CPU Thread](../../computer/hardware/cpu/thread/protocol/thread.kh) belongs to a [CPU Process](../../computer/hardware/cpu/process/process.kh). CPU context, identity and core migration belong to that domain. A GPU unit need not have a CPU thread. [Operating System → Compute](../../computer/os/os.md#compute-cores-not-threads) describes the host's core-time and address-space guarantees. The historical OS process sketch grouped address space, files, signals, child processes and accounting with a core association. That association can change without changing process identity. OS thread affinity remains a [host-specific sketch](../../computer/os/thread/os-thread-affinity.kh).

The saved instruction and stack pointers expose parts of the CPU context. Complete restoration also requires architecture-specific state. The historical native thread sketch exposes its suspended context and preserves the distinction between allowing and disallowing core migration. It does not select a particular logical processor. The relationship between historical thread priority and work weight remains open.

## Selection, resource ownership and bounds

The runtime and worker adapters own placement. Resource owners coordinate conflicting access across activities. A scheduler-local identifier alone cannot protect a resource accessed outside that scheduler. A flow owner can route packets, ACKs and timers to one continuation. Where state is shared across owners, use the synchronization contract appropriate to that resource.

Resource identifiers and exclusion rules remain with resource owners. The scheduler has no generic exclusive-resource key or ordering protocol. A flow owner can deliver ACKs and timers to its continuation and serialize conflicting access across schedulers.

Importance supplies Weight. Selection may use weight, arrival, deadlines or locality. Weight is a preference unless the runtime establishes a stronger guarantee. The scheduler can choose among compatible workers without imposing one scheduling algorithm on work.

[Time_Slice](primitive/time-slice.kh) is a positive budget of monotonic elapsed time for one assignment. [Config_Scheduler_Max_Time_Slice](config/config-scheduler-max-time-slice.kh) bounds the granted budget. A unit's minimum processing duration is a minimum grant, not a promise of CPU time or a hard wall-clock guarantee. The unit owns its internal time-slice checks and uses the same configured cooperative target that admission validates. The worker receives no slice parameter. Registration refuses a minimum larger than the configured maximum or an incompatible required guarantee. Remaining bounds are checked again at every assignment, including after waits. An insufficient remaining budget produces a work failure. A cooperative worker can exceed its budget until a safe point. An opaque operation cannot receive a hard suspension guarantee without substrate support. The scheduler never forcibly interrupts it.

[Config_Scheduler_Unfinished_Queue_Policy](config/config-scheduler-unfinished-queue-policy.kh) selects the ready queue tail or a separate deferred queue for unfinished runnable work. Waiting work is made ready by its scoped assigner. The configured selection policy determines when deferred work is eligible. [Config_Scheduler_Selection_Policy](config/config-scheduler-selection-policy.kh) can select weight-first or arrival-first ordering among eligible units. Queue selection and fairness remain system-specific decisions.

[Deadline](protocol/deadline.kh) represents an absolute time point. Its mutable owner composes [Deadline_Readonly](protocol/deadline.kh), which owns the sole getter. Work_Unit inherits that read-only view directly. [Timeout](protocol/timeout.kh) follows the same structure through [Timeout_Readonly](protocol/timeout.kh), which Work_Unit also inherits directly. Each bound may be unset. The earlier bound limits the next grant. The work owns expiry handling at its safe points. A timeout starts at first dispatch and includes waits and safe removal. A completed result can win a race with expiry after an opaque operation has returned. The scheduler cannot undo effects or forcibly interrupt a worker. Network read and write limits remain in the Network contracts.

## Identity and relationships

[Work_Unit_Identifier](protocol/work-unit-identifier.kh), [Worker_Identifier](protocol/worker-identifier.kh) and [Scheduler_Identifier](protocol/scheduler-identifier.kh) compose Identifier. Several domains can describe one retained node using the same identity value. Each domain owns the facts and edges it records on that node. The [Task and Timeline model](../../management/timeline/timeline.md#how-domains-connect-through-a-timeline) demonstrates this boundary. A request and a work unit describing the same retained subject need no connecting edge. Independent invocations have independent identities. A worker that is a view of a hardware subject may reuse its identity. A distinct worker slot retains its own identity.

A [scheduler registration](edges/scheduler-work-unit/scheduler-work-unit.md) connects a scheduler and a work unit over one admission interval. A [worker execution](edges/work-unit-worker/work-unit-worker.md) connects a work unit and a worker over one live access interval. They have separate lifecycles. Retain ended intervals as distinct edge records when graph history is required. No work/request or worker/hardware edge is created merely to connect two lenses on the same node. A distinct hardware association belongs to the adapter that establishes it.

## Observation

The get-work-unit and get-worker services return the requested subject's own detail directly. The list services return indexed identifiers by state with bounded, revision-scoped seek cursors. They do not hydrate neighboring subjects. A caller requiring registration or execution relations can use [Graph.List_Edges_By_Endpoint](../../math/graph/services/list-edges-by-endpoint/protocol/list-edges-by-endpoint.kh) against a bound graph containing the retained edges. An ended interval remains a live graph record with an end time. Local scheduler history alone does not provide a Graph query.

Management capacity must remain available when the observed scheduler is saturated. Authorization applies to each query. The Python process registry enrolls the four services for the default service scheduler. Observation is denied by default. Application composition supplies a request-scoped authorization capability through `observation_access`. A remote transport must bind it after authenticating the caller.

## Realization and history

The [coroutine model](https://en.wikipedia.org/wiki/Coroutine) supplies the useful idea of yielding and resuming a continuation. Work_Unit owns that continuation and its result. It may wait for another Work_Unit or an external resource. The scheduler decides when it resumes. Python provides cooperative generator work and cannot forcibly suspend arbitrary Python code. A native CPU or GPU adapter must establish its own completion and placement guarantees. The Python realization binds a [Flow_Context](../control-flow/protocol/flow-context.kh) to each generator and restores that binding on resume. A panic or halt leaving the generator is a confirmed terminal failure. A worker whose stop cannot be confirmed remains indeterminate. Synchronous service admission remains a separate policy for opaque calls whose caller retains its execution context.

The former Async, IsAsync and DoAsync contracts and the parameterless ExecuteAsync sketch did not identify a request, result or resumable handle. A consuming adapter binds each invocation to a work unit. The former reusable Work_Unit and separate Execution model were replaced by one invocation with its own continuation. Historical Go sketches remain with their corresponding subjects.

The earlier review separated logical thread identity and reusable work from execution. The owner revised that boundary on 2026-12-17. CPU thread and process concepts live under CPU. The review identified per-call binding, device quiescence and observation under saturation as required conditions. Native context switching, hardware placement and platform address-space switching still require platform implementations. Live transport and native guarantees require platform-specific verification.

## Single-owner network processing

A receive path can avoid a lock when one flow owner serially handles every mutation of its TCP state, including timers, ACK processing and completion callbacks. Placement on one core can help preserve locality. The owner must avoid reentrant access across suspension points or route resumed work through the same serialization boundary. Interrupts and device access also need an explicit ownership and memory-ordering contract.

A sender on another core can hand a send request to that owner. If it writes the same socket state directly, the parties need synchronization for the shared state. Multiple connections sharing a socket may also share transport or output state. Pinning each connection independently cannot protect that shared part. Per-connection placement can remove locks for disjoint state when every conflicting access follows the corresponding owner. A handoff itself may require synchronization.

## Limits and counterexamples

Placement and exclusion answer different questions. Two coroutines on one core can interleave at a yield. A device can retain access after the submitting core resumes. A single owner can avoid locks for disjoint state when all conflicting access follows its serialization boundary. Cross-owner access requires coordination by the resource owner.

A cooperative time target cannot force a safe point or guarantee CPU time. A high-weight unit waits behind an opaque operation already occupying its compatible worker. Weight-first selection can starve lower weights under sustained arrivals. A policy promising fairness or a latency bound needs an admission and capacity argument for its workload.

A readiness notification is a request to requeue, not proof that the resource is still available. Work rechecks its resource on resumption. An InFlight release requires evidence from the worker for the exact dispatch. An uncertain outcome retains the worker and open execution interval. Recovery requires evidence from the adapter.

A shared identifier is appropriate when both domains describe the same retained subject. Separate invocations of a reused request need distinct identities. Query responses describe the scheduler's retained facts at observation time. Their cursors expire when the relevant index changes. Graph queries require a graph containing the actual interval records.

The Python adapter accepts immutable canonical identifier values. Bounds stay stable for the entire registration. Mutable deadline and timeout values must be copied or frozen by their owner. Replacing a registration requires quiescence. The observed Work_State describes the phase. Execute returns its error separately, and local rethrow retains the original exception privately. The Python query index returns status without private failure details.

The Python scheduler records admitted weight and reports it in queries. It validates assignment capabilities against the current registration and dispatch. A waiting unit whose time bound expires is made runnable for its own cleanup. Unclaimed busy workers are quarantined. A transient coordinator failure is retried with a delay.

Each `Config_Scheduler_*` is a `vr` variable type over the value it configures. It carries a distinct Type identity and inherits the Variable read contract, with no scheduler-specific getter duplicating that access. The compile-time artifact supplies the configured value. The historical worker-pool sketch came from a network server and includes connection-serving lifecycle. MaxWorkersCount could cap a generic pool or worker registration, but the owner and registration behavior must be chosen first. MaxIdleWorkerDuration only makes sense where an owner creates and retires workers. The current scheduler receives externally registered workers and performs neither lifecycle operation. The historical worker-pool sketch came from a network server and includes connection-serving lifecycle. MaxWorkersCount could cap a generic pool or worker registration, but the owner and registration behavior must be chosen first. MaxIdleWorkerDuration only makes sense where an owner creates and retires workers. The current scheduler receives externally registered workers and performs neither lifecycle operation.

## Changelog

- 2026-12-17: Moved readiness notification to a dispatch-scoped work-state assigner. Work owns resource coordination and exposes no hardware or exclusive-resource identifier. Execute returns errors separately from the observed phase. Worker confirmation is required for physical release. Deadline and Timeout compose separate read-only views directly into Work_Unit, without observer wrapper types.

- 2026-12-17: Independent critique exposed unsafe or stalled wait paths, a mismatched in-flight return and unavailable worker alternatives. The contracts now require dispatch-bound release and nonblocking probes. Regression tests cover stale polls, uncertain access and coordinator recovery.

- 2026-12-17: Independent declaration review approved the revised boundaries after checking distinct invocations, restricted ingress, stale dispatch release and retained interval identities. Runtime behavior requires separate tests.

- 2026-12-17: Separated Service from its work unit, removed public interruption and dispatch tokens, and moved query detail to service responses. Shared identity lenses no longer require synthetic edges. Retained temporal relationships have distinct ownership and release boundaries.
