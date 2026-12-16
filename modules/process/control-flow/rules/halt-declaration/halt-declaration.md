---
Title: "Halt Declaration"
Start Date: 2026-10-03
ID: "497508"
---
# Halt Declaration
This rule governs an execution that ends without ordinary continuation, as described by [Control Flow → Halt](../../control-flow.md#halt). The [Halt declaration](../../protocol/halt.kh) identifies the execution context and its invalid-context error. This rule governs how a codebase exposes that operation.

## The rule
- **A halt is an operation, and it is written where the caller reads it.** When an operation may end the execution, that possibility is stated in the surface the caller sees: in the operation's own declaration, or in the contract of the type that owns it. `:144` already requires the operation to be explicit in the realization's library or contract layer, and an operation nobody can see is not explicit in that layer but announced from inside it.
- **What leads to a halt is stated with the operation, not only in its body.** The conditions under which an execution ends are written where the caller of that operation reads them, so that a reader of the call site learns what may end the run without leaving the declaration. This is the same visibility the protocol requires of an error path (`:141`, `:143`), reached from the halt's side.
- **Governance over halting is the organization's.** Which halt operations a codebase may use — all of them, some of them, or none — is configured by that organization's own tooling, per [Control Flow → Structured and Unstructured Flow as Libraries](../../control-flow.md#structured-and-unstructured-flow-as-libraries) at `:134` and [Linter → Configuration and override](../../../../computer/linter/linter.md#configuration-and-override). Turning that configuration off changes which operations a codebase uses; it does not change what a halt is or whether one exists.
- **A failure reported by nothing but a halt is a disregarded failure, and one Rule governs that.** Where the failure could have been accounted for inside the call the operation was made through, the halt is the wrong report, and the [disregarded error Rule](../../../error/rules/disregarded-error/disregarded-error.md) is what governs the case — because its subject is the failure, not the halt. A halt that ends an execution over a condition no caller could have been told about is that Rule's instance, and a halt that ends one over a condition the caller was told about is this Rule's ordinary case.

## Why it exists
The concern belongs to Control Flow. The historical proposal grouped halt and recovery under panic terminology. The current [Halt](../../protocol/halt.kh) and [Panic](../../protocol/panic.kh) contracts distinguish terminal halt from transfer to a scoped recovery boundary.

The [Control Flow model](../../control-flow.md#error-propagation) requires ordinary errors and abrupt control transfers to be visible to callers. Halt ends the current execution when its context is valid. An invalid context returns an ordinary error before termination.

Historical Go sketches in [thread](../../../../process/scheduler/thread/thread.kh) and the former runtime sources include panic and halt proposals. These archived sketches are retained as history and do not establish the contract or the grounds of this rule.

Use Halt for termination without recovery. The earlier rule refused Panic and Recover as names for halt because their meaning was unspecified. [Scoped panic recovery](../../control-flow.md#panic-and-recovery) now defines a distinct transfer and handler contract. It cannot resume a halted execution.

## Keep it or drop it
An organization may configure its tooling to permit every halt operation, to require a stated error path in preference to one, or to forbid halting in a codebase it governs — all three are conformant here, and the third is what `:144` means by governance being supplied by tooling rather than by the grammar. What an organization may not do is change what a halt is while keeping the name: a codebase in which an operation ends the execution without saying so is not relaxing this Rule, it is running under a second meaning of the same source. Dropping the Rule is dropping the obligation to state the halt, and it costs the caller the only notice it had.

## What this rule does not claim
- It does not claim a halt may not exist, nor that halting is bad. `:144` treats halt operations as legitimate and explicit, and this Rule is about where that operation is written.
- It does not prescribe which application conditions justify halting. The [Halt declaration](../../protocol/halt.kh) states the effect and invalid-context behavior.
- It does not claim a halt can be recovered. The [panic boundary](../../protocol/panic-boundary.kh) handles a separate scoped transfer and bypasses direct halts.
- It does not claim the two declarations named above become one contract, or that either survives; the model records the collision at `:78` and the declaration is not this Rule's to settle.
- It does not claim anything about what any `.kh` file in this repository does, in either direction. The code under `modules/**` is residue of an attempt to develop these ideas in another language that did not succeed, the owner has ruled that it is neither evidence nor a premise, and a rule's justification rests on the documents that own its subject — here the Control Flow protocol. Whether any declaration in this repository states a halt in its own signature was not measured, and the question is carried in the paired handoff.
- It does not restate the first Rule in this folder. A failure's carriage and a halt's declaration are two subjects, and each Rule speaks about its own.
