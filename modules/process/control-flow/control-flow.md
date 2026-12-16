---
Title: "Control Flow"
Labels: Draft
Start Date: 2026-06-29
ID: 495215
---
# Control Flow

## Abstract
Control flow determines when execution enters a scope and where it continues. This module describes the library contract across realizations. A language defines its own grammar and lowering, and the runtime defines how an abrupt termination is observed.

## Library-Defined Control Flow
A scope names a body with its own visibility and ownership boundaries. Declaring the scope does not enter it. A flow decision drives that body or changes the continuation point. The same body can be driven by different decisions.

A realization can provide decisions through library methods or explicit primitives. The compiler recognizes the language primitives it lowers. Library method names carry no special grammatical meaning.

### The Generic Form: IF/ELSE
A generic pair is useful when the condition has no more specific domain name. Both decisions must explicitly identify the same condition. Textual adjacency cannot establish that relationship. Each branch accepts the body it may execute and exposes failure of executing that body through its call contract.

The pair's members must cover complementary alternatives of the same condition and have symmetric branch contracts. The condition and the body are separate dependencies. [CF](protocol/cf.kh) names the generic library owner. Its current declaration does not yet supply the pair. A realization must supply the branch methods and their execution semantics.

### The Preferred Form: Domain-Specific Conditional Methods
When the receiver owns the condition, name the alternatives in that domain. A truth value can drive its true or false branch. An optional value can drive presence or absence. An invocation outcome can drive success or failure.

A present value can describe a failed invocation. An error occurrence cannot represent a successful invocation. The receiver of an outcome branch must therefore represent the completed invocation, including its successful case. The branch contracts are [OnSuccess](protocol/on-success.kh), [OnFailure](protocol/on-failure.kh), [OnPresent](protocol/on-present.kh) and [OnAbsent](protocol/on-absent.kh). The error returned by a selected scope describes failure of that scope.

A failure produced by executing a selected branch is separate from the condition that selected it. Skipping a branch does not execute its scope.

### Two etymologically distinct roots, not base-plus-negation
Choose distinguishable names for complementary branches. A small negation prefix is easy to miss when reading a call. Names should express the domain's actual alternatives and should not suggest that the receiver can represent a state it cannot hold.

### Flow Decision
A decision receives the scope or target it may drive. A written target is supplied at the use site. A derived target follows from the kind of decision and its enclosing execution. Return and break derive different targets. Neither needs to carry a new value when the enclosing call or traversal owns the output.

### Branch Scope
A scope describes the body and its naming boundary. It can be empty. It does not choose when it runs, and its declaration does not transfer execution. The driving operation owns that choice.

### Conditional Pair
The pair constrains the relationship between its members. Each member names a distinct alternative and the same condition, explicitly or through the same condition-bearing receiver. A type may provide several pairs when it owns several independent conditions. The pair does not determine the domain meaning of those conditions.

A realization must preserve the observable dependency between the decision and its body. The mechanism can use named scopes, closures or another explicit representation. A language's restrictions on abstraction signatures still apply to that representation.

### Halt
A halt ends the enclosing execution without its ordinary continuation. It is a flow decision. An error occurrence alone does not require a halt. Which errors justify termination and which observations or recovery are available depend on the execution and runtime contracts. A runtime may expose diagnostics without making them the definition of a halt.

### Panic and recovery
[Panic](protocol/panic.kh) transfers a declared error to the nearest dynamically enclosing [recovery boundary](protocol/panic-boundary.kh) in the same execution. A successful transfer never returns to the panic site. The error result of the operation can report failure to initiate the transfer. Without a boundary the execution terminates with the panic cause.

The [Flow_Scope](protocol/flow-scope.kh) exposes invocation through RunScope. The boundary drives it with the same [Flow_Context](protocol/flow-context.kh) that identifies the current execution's dynamic chain. Ordinary completion and ordinary errors leave through the boundary unchanged. On panic, the boundary is removed before it invokes [Recover](protocol/panic-recovery.kh) with the context and cause. Successful recovery continues after the boundary. An error returned by the handler propagates as an ordinary error. A panic in the handler reaches the next enclosing boundary. A direct Halt bypasses recovery and cannot resume the halted execution.

The context belongs to one execution and cannot be used concurrently by another. Its Flow_ExecutionID identifies that execution across suspension. The runtime binds the context to the live continuation and validates that binding against the current execution on invocation. An observed ID alone grants no authority to use a context. RunScope, WithPanicRecovery, Panic and Halt reject an inactive or foreign context as an ordinary invocation error before changing control flow. A successful panic transfer never returns. A separately submitted execution receives its own context.

The boundary follows the execution across suspension and reassignment. It cannot catch a panic from another execution sharing a Worker or from an asynchronously submitted child. Recovery neither retries work nor reverses its effects. A realization must distinguish an observed terminal cause from a worker whose stop cannot be confirmed.

The historical Flow note questioned implicit exception transfer when explicit error results suffice. Ordinary fallible operations retain explicit error paths. A panic boundary is an explicit opt-in for abnormal transfer, with its scope and handler visible at the call site. The performance concern remains a measurement question for each realization.

The [Python realization](flow.py) drives generator scopes and handlers. The scheduler activates the context only while advancing its execution. A generator can suspend within a boundary and resume on another worker. Ordinary Python exceptions are not caught by the panic boundary. Other execution substrates must supply their own binding and transfer mechanism.

### Repetition
Repetition combines a body with decisions to continue or leave it. A collection owns the meaning and order of traversal. Its iteration contract determines when a reported error stops traversal. Other forms of repetition can supply their own conditions and targets.

## Structured and Unstructured Flow as Libraries
Structured branches and explicit jumps can be built over the same execution primitives. Neither receives a privileged library name from the grammar. An organization can govern the permitted constructs through its tooling and mandate a structured library for its own projects.

A replaceable flow library must preserve the dependencies of the bodies it drives. A project's restrictions on jumps do not change the meaning of the underlying scope or require a compiler to recognize a particular library's method names.

## Error Propagation
A fallible operation exposes its error path in its call contract. The caller handles or routes that path. Tooling can check that it remains visible and is accounted for. [Error](../error/error.md) owns the meaning of an error occurrence.

A language need not introduce implicit exception transfer to express a fallible iteration. The traversal contract can expose the failure and the caller can decide how to route it. The performance of a particular exception or explicit-result implementation depends on its realization and requires measurement.

Propagation changes the ordinary execution path when the caller routes a failure. Handling an error, stopping a traversal and halting an execution have different consequences. The contract that owns each decision specifies its effect.

## Mechanism Summary
A realization supplies the mechanism that drives scopes and transfers control. A compiler can lower that mechanism to its own execution primitives. Tooling can check error routing and permitted library use without binding the grammar to a specific library.

## The Names to Use and the Names to Refuse
Use Scope for the body, Boolean for a truth value and a domain-specific name for a condition owned by another type. Decision names the operation that changes course. Conditional Pair names the relationship between complementary decisions.

Material implication belongs to [Boolean](../../math/boolean/protocol/implies.kh). It relates truth values and does not drive execution. Use Iteration for collection traversal and Halt for abrupt termination. A jump target and a scope are distinct concepts, even when a realization uses a jump to enter a scope.

Branch, Block and CodeBlock introduce competing names for that boundary, while Label suggests a jump target. Use Error for the error occurrence. Panic and Recover name the scoped transfer and handling contracts described above. Halt ends the execution without entering a recovery boundary.

## The Relations
A decision drives a scope. A conditional pair relates two decisions over one condition. The receiver supplies the condition for domain-specific branches. A halt ends the execution within which the other decisions operate.

Event delivery addresses listeners. Delivery changes the recipient's behavior under its own contract and does not by itself transfer the caller's continuation. Blocking and waiting are described by their execution and synchronization contracts. [Process Scheduler](../scheduler/scheduler.md) owns assignment and resumption.

## Topics to Be Developed Here
The choice of error capabilities that justify termination and the diagnostics available after a halt remain open. Recovery applies to scoped panic transfer. It does not restart a halted execution.
