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

[RegisterWork](protocol/scheduler.kh) admits and queues a unit after validating compatible capacity and the configured target. It returns the work identifier or an error without leaving ownership on refusal. A busy compatible worker can satisfy admission. A placement requirement must be established by the adapter for the whole live access period.

[UnregisterWork](protocol/scheduler.kh) removes a queued or safely waiting unit when no worker or device retains access. It refuses active and uncertain work. Removal leaves the continuation with its owner and invalidates the old wake subscription. Re-registration checks the current latched condition. Removal before the first execution is still a registration interval.

The scheduler drives selection and dispatch internally. It never interrupts work because a caller changed its mind. The work owner can convey changed intent through a channel or another resource it owns. Work checks that intent at its own safe points and decides how to finish. Deadline and timeout do not authorize interruption. Close stops admission and leaves live access intact.

A Service is a reusable callable offer. The consuming runtime binds each invocation to work. [sRPC incoming calls](../../net/srpc/protocol/incoming-call.kh) own their incoming socket binding and call identity. Local invocation can use a bound callable without a network transport. Each independent invocation has its own progress and identity even when the request object is reused. Delegation from HandleIncoming to Invoke for the same invocation does not create another unit.

## Suspension and completion

The worker receives the Work_Unit directly through Dispatch. Dispatch establishes worker authority and placement. Execute advances the unit's continuation. Their inputs and authorities differ, so they have separate contracts. Work advances at its own safe points and reports its state. The scheduler's execution authority is internal, exclusive and single-use for the current dispatch. A stale or duplicate execution cannot enter the work. No public assignment token or cancellation request is required.

A waiting unit exposes a latched [Wait_Condition](protocol/wait-condition.kh). A signal received before waiting remains visible. The scheduler checks waiting units even when no work is ready. A [Work_Unit_Wait](protocol/work-unit-wait.kh) can await a child's confirmed completion, failure or voluntary cancellation. The scheduler checks dependency cycles and ordered-key barriers among its registered units. Unknown and cross-scheduler dependencies require external coordination.

InFlight means a worker or device still has access to the work or its resources. Only confirmed release for the exact dispatch closes that access interval. A duplicate or stale completion cannot release a later dispatch. An uncertain stop quarantines the worker and exclusion key. Timeout, shutdown and caller disinterest cannot establish release. A completed opaque operation may win a race with expiry.

## Workers and placement

[Worker](protocol/worker.kh) reports its [state](protocol/worker-state.kh), executes a Work_Unit under the scheduler's internal exclusive authority. Idle, Busy, Unavailable and Quarantined describe availability and safety. ValidateWork checks compatibility against the unit's declared requirements. The worker adapter must establish the requested placement when dispatching. A status observation is not a reservation. The scheduler atomically claims the worker after checking eligibility.

A [CPU_Worker](adapters/cpu-worker.kh) identifies its logical processor. A placement policy can select a logical processor or a worker associated with a physical core. A platform adapter must establish and maintain the requested placement or refuse it. A GPU worker may represent a device or supported device slot. The platform adapter must establish the requested hardware placement. A hardware reference alone does not prove a placement guarantee. Multiple worker slots may reference the same hardware. Hosted workers may have no hardware reference. Hardware identity belongs to the hardware domain.

[CPU Thread](../../computer/hardware/cpu/thread/protocol/thread.kh) belongs to a [CPU Process](../../computer/hardware/cpu/process/process.kh). CPU context, identity and core migration belong to that domain. A GPU unit need not have a CPU thread. [Operating System → Compute](../../computer/os/os.md#compute-cores-not-threads) describes the host's core-time and address-space guarantees. The historical OS process sketch grouped address space, files, signals, child processes and accounting with a core association. That association can change without changing process identity. OS thread affinity remains a [host-specific sketch](../../computer/os/thread/os-thread-affinity.kh).

The saved instruction and stack pointers expose parts of the CPU context. Complete restoration also requires architecture-specific state. The historical native thread sketch exposes its suspended context and preserves the distinction between allowing and disallowing core migration. It does not select a particular logical processor. The relationship between historical thread priority and work weight remains open.

## Selection, resource ownership and bounds

Work may request a worker or hardware identity. The scheduler asks a worker to validate the work and reserves compatible capacity before dispatch. The worker must honor placement throughout the live access interval or refuse. A matching identifier alone does not establish support.

An optional exclusive resource identifier names a resource whose live effects must not overlap within this scheduler. The identifier describes the resource, such as a flow, and can reuse its existing identity. A waiting unit releases its claim only after confirmed quiescence. [Config_Scheduler_Resource_Order](config/config-scheduler-resource-order.kh) controls whether the scheduler preserves registration order for units sharing a resource. That choice belongs to the scheduler. Ordered waiting can deadlock when a later unit must wake its predecessor. The scheduler detects local dependency cycles, and a flow owner should deliver ACKs or timers directly to the owning continuation. Cross-scheduler access requires coordination by the resource owner.

Importance supplies Weight. Selection may use weight, arrival, deadlines or locality. Weight is a preference unless a policy establishes a stronger guarantee. Consumers can specify placement without adopting one scheduling algorithm.

[Time_Slice](primitive/time-slice.kh) is a positive budget of monotonic elapsed time for one assignment. [Config_Scheduler_Max_Time_Slice](config/config-scheduler-max-time-slice.kh) bounds the granted budget. A unit's minimum processing duration is a minimum grant, not a promise of CPU time or a hard wall-clock guarantee. The unit owns its internal time-slice checks and uses the same configured cooperative target that admission validates. The worker receives no slice parameter. Registration refuses a minimum larger than the configured maximum or an incompatible required guarantee. Remaining bounds are checked again at every assignment, including after waits. An insufficient remaining budget produces a work failure. A cooperative worker can exceed its budget until a safe point. An opaque operation cannot receive a hard suspension guarantee without substrate support. The scheduler never forcibly interrupts it.

[Config_Scheduler_Unfinished_Queue_Policy](config/config-scheduler-unfinished-queue-policy.kh) selects the ready queue tail or a separate deferred queue for unfinished runnable work. Waiting work remains on its wait condition. The configured selection policy determines when deferred work is eligible. [Config_Scheduler_Selection_Policy](config/config-scheduler-selection-policy.kh) can select weight-first or arrival-first ordering among eligible units. Configuration is bound when the artifact is compiled. Changing it requires a new artifact. Queue selection and fairness remain system-specific decisions.

A [Deadline](protocol/deadline.kh) represents an absolute time point. Work observes [Observer_Deadline](protocol/deadline.observers.kh) and [Observer_Timeout](protocol/timeout.observers.kh) without exposing setters. The existing Deadline declaration still uses its legacy getter and awaits owner approval for migration to the observer. A [Timeout](protocol/timeout.kh) is elapsed monotonic time from first assignment, including subsequent waits. Either can be unset. The earlier bound limits the next grant. The work owns expiry handling at its safe points. A timeout starts at first dispatch and includes waits and safe removal. A completed result can win a race with expiry after an opaque operation has returned. The scheduler cannot undo effects or forcibly interrupt a worker. Network read and write limits remain in the Network contracts.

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

Placement and exclusion answer different questions. Two coroutines on one core can interleave at a yield. A device can retain access after the submitting core resumes. A resource identifier prevents overlapping live access only within the scheduler that owns the claim, and only until the work confirms release. Cross-scheduler access requires coordination by the resource owner. Affinity can improve locality and can support a single-owner design when all access follows that design.

A cooperative time target cannot force a safe point or guarantee CPU time. A high-weight unit waits behind an opaque operation already occupying its compatible worker. Weight-first selection can starve lower weights under sustained arrivals. A policy promising fairness or a latency bound needs an admission and capacity argument for its workload.

A readiness probe must return promptly. For an in-flight operation its producer must bind completion to the exact dispatch and confirm that all physical access has ceased. A new wrapper around an old event cannot establish this. An uncertain outcome retains the worker, key and open execution interval. Recovery requires evidence from the adapter.

A shared identifier is appropriate when both domains describe the same retained subject. Separate invocations of a reused request need distinct identities. Query responses describe the scheduler's retained facts at observation time. Their cursors expire when the relevant index changes. Graph queries require a graph containing the actual interval records.

The Python adapter accepts immutable canonical identifier values. Other adapters must compare the complete identifier through its owner’s equivalence contract and refuse an unverified comparison. A scheduling requirement stays stable for the entire registration. Mutable deadline, timeout or identifier values must be copied or frozen by their owner. Replacing a registration requires quiescence. The observed Work_State can carry a failure description. The Python query index returns status without private failure details; local rethrow retains the original exception privately. A worker's idle status and a successful validation do not reserve hardware. The adapter must establish placement at execution and retain it until physical release. Unknown support is refused.

The Python scheduler records the admitted weight and reports that value in queries. It polls outside its lock and checks the registration, dispatch and wait generation before applying a result or error. A failed ordinary wait resumes work for its own cleanup. A failed in-flight probe retains the claim and quarantines the worker. Unexpected unclaimed busy workers are quarantined. A transient coordinator failure is retried with a delay. Diagnostic detection of reused conditions does not establish physical completion.

## Changelog

- 2026-12-17: Removed the intermediate scheduling policy and key contracts. Work exposes read-only bounds and placement requirements, and the scheduler owns resource ordering. Worker dispatch is distinct from continuation execution. Service invocation binding belongs to its consuming adapter, with incoming socket binding owned by sRPC. Failure details are immutable observations of a work state.

- 2026-12-17: Independent critique exposed unsafe or stalled wait paths, a mismatched in-flight return and unavailable worker alternatives. The contracts now require dispatch-bound release and nonblocking probes. Regression tests cover stale polls, uncertain access and coordinator recovery.

- 2026-12-17: Independent declaration review approved the revised boundaries after checking distinct invocations, restricted ingress, stale dispatch release and retained interval identities. Runtime behavior requires separate tests.

- 2026-12-17: Separated Service from its work unit, removed public interruption and dispatch tokens, and moved query detail to service responses. Shared identity lenses no longer require synthetic edges. Retained temporal relationships have distinct ownership and release boundaries.
