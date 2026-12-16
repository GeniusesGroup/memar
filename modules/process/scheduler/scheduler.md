# Scheduler

A Scheduler assigns ready executions to Workers. A Work_Unit describes reusable work. Each submission creates a distinct Execution with its own progress, result and continuation. A Worker supplies logical execution capacity and may serve different executions over time. A CPU core or hardware logical processor can host that capacity without defining the identity of the Worker or the work.

The [Scheduler](protocol/scheduler.kh) orders ready executions by weight and preserves arrival order for equal weights. Assignment removes an execution from the ready queue and claims it for one worker atomically. The claim is single-use. A scheduler must prevent duplicate queue membership and concurrent execution of the same continuation.

A [Time_Slice](protocol/time-slice.kh) is a positive budget of monotonic elapsed time while an assignment is held. When it expires, an unfinished runnable execution becomes ready again. A waiting execution becomes ready only after its latched condition is observed. The scheduler observes waiting conditions even while its ready queue is empty. A resumed execution rechecks the resource it needs.

A [Preemptive_Worker](protocol/preemptive-worker.kh) must suspend supported executions within its declared latency after expiry. Its substrate must preserve the continuation even when no cooperative safe point is reached. A [Worker](protocol/worker.kh) used cooperatively may exceed the budget until a safe point. An opaque blocking operation cannot receive a hard suspension guarantee unless the substrate supports it. A worker must reject unsupported execution representations before claiming them.

Work failure is terminal and is observable through the Execution. A worker error is a separate failure of the execution mechanism. If the previous worker's stop cannot be confirmed, the execution remains indeterminate and cannot be reassigned. Suspending work does not retry it or undo its effects.

A [Deadline](protocol/deadline.kh) names a target completion instant. A [Timeout](protocol/timeout.kh) is an elapsed allowance measured from the start specified by the waiting contract. Neither implies cancellation or rollback. The owner of a wait or operation specifies what happens when its allowance expires. [Deadline_Work_Unit](protocol/deadline-work-unit.kh) and [Timeout_Work_Unit](protocol/timeout-work-unit.kh) expose optional bounds. The waiting contract defines the timeout start and expiry effect. Network read and write limits remain in the Network contracts.

The Python realization provides cooperative generator execution and accepts other workers that implement the declared contract. It cannot forcibly suspend arbitrary Python code. Synchronous service admission remains a separate policy for opaque calls whose caller retains its execution context.
