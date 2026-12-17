# CPU

A physical core executes instructions and may expose more than one logical processor. A [Logical_Processor](protocol/logical-processor.kh) represents a hardware execution context. A software worker can use different logical processors over time.

A [Processor_Context](protocol/processor-context.kh) represents the machine state saved for a suspended native instruction stream. Its register layout depends on the architecture. Instruction and stack pointer observations expose part of that state. Restoring execution also requires the remaining architecture-specific state.

The [Native_Thread](../../../process/scheduler/thread/protocol/native-thread.kh) associates a suspended logical thread with its saved processor context. The scheduler owns thread identity, waiting and migration permission. The CPU owns the representation of machine state. A generator or other non-native continuation need not have a processor context.

## Changelog

- 2026-12-17: Independent review approved the optional native-thread association and CPU context boundary. The review confirmed that a logical thread can exist without a saved machine context.
