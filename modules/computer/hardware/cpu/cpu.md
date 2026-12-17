# CPU

A physical core executes instructions and may expose more than one logical processor. A [Logical_Processor](protocol/logical-processor.kh) represents a hardware execution context. A software worker can use different logical processors over time.

A [Processor_Context](protocol/processor-context.kh) represents the machine state saved for a suspended native instruction stream. Its register layout depends on the architecture. Instruction and stack pointer observations expose part of that state. Restoring execution also requires the remaining architecture-specific state.

The [Thread](thread/protocol/thread.kh) has an identity, process association, status and wait reason. A [Native_Thread](thread/protocol/native-thread.kh) associates a suspended thread with its saved processor context and core-migration permission. The [Process](process/process.kh) groups threads sharing an execution address space. Its representation and hardware address-space switching depend on the platform. Historical files retain the original process resources and thread lifecycle sketches.

The scheduler may use a CPU worker to advance work. A generator or other non-native continuation need not have a CPU thread or processor context. Logical processors expose the hardware identifier used by placement policies. A core selection is a scheduling constraint. The scheduler must separately enforce keyed exclusion when requested.

## Changelog

- 2026-12-17: Independent review approved the optional native-thread association and CPU context boundary. The review confirmed that a logical thread can exist without a saved machine context.
- 2026-12-17: The owner placed Thread and Process in CPU. Their original sketches moved with the contracts. Process address-space representation remains platform-specific.
