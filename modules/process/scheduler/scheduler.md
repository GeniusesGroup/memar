# Scheduler

A Scheduler assigns ready executions to Workers. A Work_Unit describes reusable work. Each submission creates a distinct Execution with its own progress, result and continuation. A Worker supplies logical execution capacity and may serve different executions over time. A CPU core or hardware logical processor can host that capacity without defining the identity of the Worker or the work.

[Scheduling and Concurrency](concurrency.md) describes the substrate and its relationship to synchronization. A [Thread](thread/protocol/thread.kh) can identify a logical execution context across assignments. Its ID is captured at the time of a race event. A Worker may run another execution while that context waits, and the original execution may resume on a different Worker. Sleep and yield concern the active continuation. Thread identity supplies no hardware affinity guarantee.

The [CPU logical processor](../../computer/hardware/cpu/protocol/logical-processor.kh) is hardware capacity. [Operating System → Compute](../../computer/os/os.md#compute-cores-not-threads) describes the host's core-time and address-space guarantees. The historical [OS process sketch](../../computer/os/process/process.kh) includes address space, files, signals and accounting. Those host concerns do not define a scheduler's Work_Unit or Worker. Native unikernels can schedule without a traditional OS process or thread.

## Work and execution

A Work_Unit supplies CreateExecution. Each call creates an independent Execution, including when the same work is submitted twice. An Execution owns progress, continuation and outcome. A Worker runs one exclusive assignment for a slice, then may run another execution. A worker need not be a CPU or a software thread.

SubmitWork accepts a Work_Unit and weight and returns the execution handle or a submission error. It does not wait for the work to finish. Completion may occur before the caller observes the handle, and submission does not promise a dedicated thread. Creating an execution may itself require work by the supplied factory.

The former Async and Async_Execution declarations did not identify the work being submitted. IsAsync and the proposed parameterless DoAsync could not return an execution handle or distinguish two submissions. ExecuteAsync had the same missing input. SubmitWork owns the operation and explicitly connects Work_Unit to Execution. The historical runtime contract used DoAsync to suggest a new thread for blocking work. Blocking behavior and thread placement are separate concerns.

[Synchronization](../sync/sync.md) owns wait-list and resource guarantees. The scheduler owns the transition from waiting to ready.

## Native execution

The historical runtime Thread was a user-level thread. Its identity, sleep, yield, status and wait reason belong to scheduling. Its program counter, registers and stack require machine-specific handling when a native implementation suspends an instruction stream. The CPU's [Processor_Context](../../computer/hardware/cpu/protocol/processor-context.kh) represents that saved state. A [Native_Thread](thread/protocol/native-thread.kh) exposes its context while suspended. Its core-migration permission preserves the historical allowChangeCPUCore distinction. It does not specify a particular core or a hardware logical processor. The address observers expose two aspects of the context and do not provide a complete restoration procedure. A generator continuation has no required CPU context. How to represent a specific core affinity and how thread priority relates to work weight remain open design questions.

The original process sketch recorded coreID alongside address space, globals, open files, child processes, alarms, signals and accounting. The [OS sketch](../../computer/os/process/process.kh) retains this historical grouping. A core association can change and does not establish process identity. OS thread affinity is retained as a [host-specific historical sketch](../../computer/os/thread/os-thread-affinity.kh).

The [Scheduler](protocol/scheduler.kh) orders ready executions by weight and preserves arrival order for equal weights. Assignment removes an execution from the ready queue and claims it for one worker atomically. The claim is single-use. A scheduler must prevent duplicate queue membership and concurrent execution of the same continuation.

A [Time_Slice](protocol/time-slice.kh) is a positive budget of monotonic elapsed time while an assignment is held. When it expires, an unfinished runnable execution becomes ready again. A waiting execution becomes ready only after its latched condition is observed. The scheduler observes waiting conditions even while its ready queue is empty. A resumed execution rechecks the resource it needs.

A [Preemptive_Worker](protocol/preemptive-worker.kh) must suspend supported executions within its declared latency after expiry. Its substrate must preserve the continuation even when no cooperative safe point is reached. A [Worker](protocol/worker.kh) used cooperatively may exceed the budget until a safe point. An opaque blocking operation cannot receive a hard suspension guarantee unless the substrate supports it. A worker must reject unsupported execution representations before claiming them.

[Execution_State](protocol/execution-state.kh) exposes predicates for the execution phase. The [primitive value role](primitive/execution-state.kh) represents a state. [Weight](protocol/weight.kh) provides ordering and explicit, highest and lowest settings. Its [value role](primitive/weight.kh) carries the weight.

Work failure is terminal and is observable through the Execution. A worker error is a separate failure of the execution mechanism. If the previous worker's stop cannot be confirmed, the execution remains indeterminate and cannot be reassigned. Suspending work does not retry it or undo its effects.

[SubmitBoundedWork](protocol/scheduler.kh) accepts a [Deadline](protocol/deadline.kh) and [Timeout](protocol/timeout.kh) for one submission. Each may be unset. A deadline is an absolute time point. A timeout is elapsed monotonic time from the first assignment, including subsequent waits. Submission validates and captures each bound and the weight, so later changes to the supplied values do not alter queued executions. Ordinary SubmitWork has no bounds. When both bounds are set, the earlier expiry limits the slice. The scheduler reports expiry as an execution failure at a safe point or while observing a wait. A completed result is preserved even if an opaque operation returned after its bound. Expiry cannot undo effects or forcibly interrupt an unsupported worker. Network read and write limits remain in the Network contracts.

The Python realization provides cooperative generator execution and accepts other workers that implement the declared contract. It binds a [Flow_Context](../control-flow/protocol/flow-context.kh) to each generator execution and restores that binding when it resumes. A panic or halt that leaves the generator is a confirmed terminal failure. A worker whose stop cannot be confirmed remains indeterminate. The Python realization cannot forcibly suspend arbitrary Python code. Synchronous service admission remains a separate policy for opaque calls whose caller retains its execution context.

## Changelog

- 2026-12-17: Independent review approved the Work_Unit, Execution and Worker boundary, per-submission bounds and removal of the redundant async declarations. The review distinguished native CPU context from logical thread identity and required bounds to be captured at submission.
