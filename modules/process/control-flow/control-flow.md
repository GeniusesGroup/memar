---
Title: "Control Flow"
Labels: Draft
Start Date: 2026-06-29
ID: 495215
---
# Control Flow

## Abstract
This document is the framework-level home for Memar's control-flow **library** protocol: the rules governing how execution changes course in systems built with Memar, independent of any language. It holds the design of library-defined control flow — the generic `IF`/`ELSE` form, the preferred domain-specific conditional methods, the mechanism summary, structured and unstructured flow as equal library constructs, and the error-propagation model — the naming convention for domain-specific conditional method pairs (two etymologically distinct roots rather than base-plus-negation); the library model (concepts, ownership, relations, names); and the evidence settlements for the questions that blocked the first declarations. Grammar-level facts belong to each language's own documents (that Khayyam's grammar ships no branching, looping, or exception syntax, grouping branch bodies with a single inert `sc` primitive, is stated in Khayyam (`modules/computer/khayyam/khayyam.md`)). Compiler-facing flow-management obligations live under [Compiler](../../computer/compiler/compiler.md) and the [Flow Management Model](../../computer/compiler/flow-management.md), not here. Topics still open on the library side include the full conditional-pair well-formedness contract, iteration-shaped flow beyond Container_Iteration, and Halt semantics versus Error classes.

## Introduction

### Motivation
`IF`/`ELSE` are only a generic default: developers should prefer domain-specific conditional methods whose name expresses the actual condition (e.g. for branching on whether a method returned an error, rather than asking an `Error` occurrence whether it is null). Why the Khayyam grammar contains none of these mechanisms is a language-layer fact stated in Khayyam (`modules/computer/khayyam/khayyam.md`); the reasons individual constructs were refused by the grammar are recorded in this document's changelog. A framework-level protocol layer remains above the grammar facts: what rules a conditional pair must satisfy to be a well-formed protocol participant, what the standard library's success/failure branching pair should be named and where it should live, and how control flow behaves across boundary crossings where no language mechanism exists. Naming such pairs carelessly carries real readability risk: an antonym pair built by negation-prefix, such as `IfErrorOccurred`/`IfErrorNotOccurred`, is dangerously easy to misread, since the `Not`/no-`Not` difference is visually subtle both for a human skimming a diff and for an AI assistant reading code quickly.

## Explanation

### Two etymologically distinct roots, not base-plus-negation
For conditional pairs in general, prefer two etymologically distinct roots over a base term plus its negation — e.g. `Failed`/`Succeeded`-style pairs rather than `X`/`NotX`-style pairs. This makes each branch immediately, visually distinguishable rather than requiring the reader to notice a single added/missing word.

### Candidates for the success/failure branching pair
For the specific, very common case of branching on an `Error` value's success or failure, several naming and placement directions were explored during design discussion but none has been finalized. Not yet finalized — pending resolution of the Unresolved questions below.

- `IfErrorOccurred`/`IfErrorNotOccurred` — a negation-prefix pair whose visual similarity can make the branches easy to misread.
- `IfFailed`/`IfSucceeded` as methods on the parent type — the receiver supplies the domain context that a global name lacks; the naming pair itself remains open (see the Unresolved questions).
- `storageErr.OnFailure(...)` / `storageErr.OnSuccess(...)` as instance methods on the `Error` value itself — the receiver supplies domain context, while the semantic question remains open: whether success belongs on `Error` or on a more general shared abstraction.
- `storageErr.OnPresent(...)` / `storageErr.OnAbsent(...)` — a candidate built around the presence/absence behavior a type may expose as a contract term ([Memory → Absence is a type's contract](../../computer/memory/memory.md#absence-is-a-types-contract-not-a-universal-machine-condition)), framed around whether a value exists rather than whether a business operation succeeded.

### Library-Defined Control Flow
In this protocol's model, flow constructs — conditionals, loops, jumps, and domain-specific branch methods — are explicit operations over the primitive that groups a branch body. A realization may package these operations as library methods, compiler intrinsics, or another explicit mechanism. Khayyam is one realization example: its grammar ships no control-flow keywords or logical operators, and its control-flow abstractions are library-level method calls brought into scope explicitly via `in`. Across realizations, the common denominator is the branch-grouping primitive, not how a particular library or compiler drives it — an analysis tool that listens to scope-entry/exit and branch events understands every realization's flow.

A code scope names *what* would run; an explicit control-flow operation decides *when*. A mid-scope return operation is therefore ordinary control flow, and a break operation is likewise an explicit branch decision. The model keeps the scope and the transition as distinct concerns.

An exit is a decision for the same reason, and the reason is what it has instead of a name and a value. It declares nothing — no name comes into being at the point an execution stops early — and it carries nothing: what the body was producing reaches its driver through the variables the driver handed it, not through the exit ([Compiler → The branch body a flow-control module receives](../../computer/compiler/compiler.md#the-branch-body-a-flow-control-module-receives)). What it does have is a *target*, and the target is not written at the point of use but derived from the decision itself: past the call for a return, and somewhere else for a break. That is the whole of its content, which is why it can be understood in no other terms than control's — it says where execution continues, and a thing that says nothing about where execution continues is a value or a declaration, not this. The consequence for a language is the one Khayyam → Scope (`modules/math/type-scope/type-scope.md`) states for its own: what ends an execution before a body's last command is a method on some type, and a method carries a target as well as everything else a call carries, so nothing about the operation needs a word of the grammar to be said.

#### The Generic Form: IF/ELSE
A realization may expose a generic conditional abstraction that receives an explicit branch scope. The following Khayyam source is one realization of that generic form:

```khayyam
tp IF in "memar/process/control-flow/if.kh"
tp ELSE in "memar/process/control-flow/else.kh"
tp Error in "memar/process/error/error.kh"

tp CheckSomeThing mt (self DataService) (data Data) (err Error) {
  tp isValid vr { Status }
  self.validator.Check(data)(isValid)

  IF(isValid, ValidData)
  tp ValidData sc {
      // Code scope to execute if valid
  }
  ELSE(isValid, InvalidData)
  tp InvalidData sc {
      // Code scope to execute if invalid
  }
}
```

`ELSE` always takes an explicit reference back to the same condition value it pairs with; the construct carries its dependencies in its own arguments rather than relying on position or surrounding text. A realization may express that rule through named scopes, explicit closures, or another mechanism with the same observable dependency boundary.

The forms of this family — `IF`, `ELSE`, and the loop, jump, return, break, and halt operations this document names — are one family of operations over the branch-grouping primitive; the protocol states their behavior, and how a realization distributes them across types and files is that realization's layout. In Khayyam each form is a method, so it names a parent type in its owner group and a call writes that type, or a variable of it, before the dot and both variable groups after it (Khayyam → Declaration and call groups (`modules/computer/khayyam/khayyam.md#declaration-and-call-groups`)). Which type owns the forms in Khayyam, and what category that owner has, is open in the handoff; until it is settled, the Khayyam examples in this document write the call without its owner and its influenced group, and their `in` lines stand for wherever that owner is declared.

#### The Preferred Form: Domain-Specific Conditional Methods
`IF`/`ELSE` are a generic default only — a last resort when no more specific name exists. In real domain code, the condition being tested almost always has a name that is far more expressive than a generic boolean check. When that name exists, use it.

Consider a payment processing method that saves a transaction to a storage service. Instead of:

```khayyam
tp IF in "memar/process/control-flow/if.kh"
tp ELSE in "memar/process/control-flow/else.kh"

tp ProcessPayment mt (self PaymentService) (req PaymentRequest) (err Error) {
  tp transaction vr { Transaction }
  req.Transaction()(transaction)

  tp saveErr vr { StorageError }
  self.storage.Save(transaction)(saveErr)

  tp saveFailed vr { Boolean }
  // A method-result contract, not Error.IsNull, supplies this condition.
  IF(saveFailed, PaymentFailed)
  tp PaymentFailed sc {
      // ...
  }
  ELSE(saveFailed, PaymentSaved)
  tp PaymentSaved sc {
      // ...
  }
}
```

A future method-result contract may expose domain-named conditional behavior; the example below expresses the intended call shape, but its scope parameter is not yet modeled by Khayyam:

```khayyam
tp Error in "memar/process/error/error.kh"
tp Logger in "memar/process/log/logger.kh"

tp ProcessPayment mt (self PaymentService) (req PaymentRequest) (err Error) {
    tp transaction vr { Transaction }
    req.Transaction()(transaction)

    tp saveErr vr { StorageError }
    self.storage.Save(transaction)(saveErr)

    saveErr.OnAbsent(PaymentRecorded)
    tp PaymentRecorded sc {
        // storage succeeded — no error was present
        // continue processing
    }

    saveErr.OnPresent(PaymentStorageFailed)
    tp PaymentStorageFailed sc {
        // storage failed — a real error is present
        // log it with context, return a layer-appropriate error (naming and layering of this error path is an open question owned by [The Error](error.md))
        tp logEntry vr { StorageFailureLog }
        logEntry.From(saveErr)()
        tp transactionID vr { TransactionID }
        req.TransactionID()(transactionID)
        logEntry.AttachContext(self.InstanceID, transactionID)()
        Logger.DispatchEvent(logEntry)()

        err.CloneFrom(ErrPaymentTemporarilyUnavailable)()
    }
}
```

The name `OnAbsent` / `OnPresent` directly expresses the semantics of the check (is an error *present* or *absent*?), which is both self-documenting and visually distinct — the two branch names cannot be confused for each other by a reader skimming a diff, unlike a pair built by negation prefix (the naming convention for such presence/absence or success/failure branch pairs is still an open question — see Unresolved questions).

This pattern generalizes: whenever a capsule result has a natural binary or multi-way interpretation meaningful to its domain (valid/invalid, found/not-found, granted/denied), the capsule itself should expose conditional methods by those names, so the calling code never reduces a rich domain event to a naked boolean check. For a truth value itself, that preferred pair is `True.OnTrue(Scope)` / `False.OnFalse(Scope)` — methods on `True`/`False`, not on `CF` and not composed into Boolean algebra.

Looping is built the same way: a realization can provide low-level compiler-intrinsic jump methods for repetition and use its collection-iteration contract, keeping the control-flow policy in named methods rather than raw pointer/index manipulation.

#### Mechanism Summary
- **Syntax Minimalism:** foundational execution jumps and condition evaluations are standard method calls tied to specific execution contexts, leaving the choice of syntax to each realization.
- **Library-Level Abstraction:** advanced control flow is implemented through named library methods and modules.
- **Explicit Scope & Tooling Assistance:** each realization makes the visibility and import rules explicit, while an LSP or developer assistant can reduce the resulting friction without introducing compiler magic.
- **Linter Governance over Compiler Dictatorship:** organizations can configure their Linter to block raw intrinsic jump methods and mandate their own approved control-flow libraries, without changing the protocol.
- **Explicit Logical Operations:** a realization may express boolean and conditional logic through named capsule methods; its compiler may optimize those method chains into hardware instructions while preserving the protocol's semantics.

### Structured and Unstructured Flow as Libraries
The model supports both structured and unstructured flow as ordinary library constructs built on the same underlying primitives (in a realization such as Khayyam, the `sc` subtype and the compiler's jump/branch intrinsics): a `GOTO`-style jump method is exactly as valid, and exactly as unprivileged, as an `IF`/`ELSE` pair. Both are ordinary library constructs, and a realization's Linter supplies any project-specific governance over their use. An organization that wants to forbid raw jump methods in its own codebase, or mandate structured constructs exclusively, can do so with its Linter — without asking a language to make that choice, once, for every program realized in it.

Structured, unstructured, and domain-named conditionals are paradigms known today on conventional execution models — this document does not claim that list is closed. Nothing in the model couples a control-flow model to a particular computation substrate: a different paradigm can be added as another library over the realization's underlying control-flow primitives, exactly as `IF`/`ELSE` or `GOTO` are added in a realization today.

### Error Propagation
Error propagation is a form of control flow: whenever execution leaves its normal path because a fallible operation failed, control flow changes just as surely as it does inside an `IF`/`ELSE` branch — the only question is which method carries the change. What an error *is*, and what contract it must satisfy to count as one, is defined once, independent of any language, in [The Error](../error/error.md); this document is concerned only with how execution continues once one has occurred. The Khayyam grammar is one realization-specific illustration: it offers no dedicated error syntax, a choice that belongs to that language's layer — see The Grammar Refuses Protocol Semantics (`modules/computer/khayyam/khayyam.md`).

A method that can fail exposes an explicit error path in the realization's call contract. The protocol requires that path to remain visible and governable; the realization may express it as an output value, a result type, or another explicit mechanism, and its tooling checks that the path is handled or routed.

- **Visible Error Paths:** every fallible operation exposes its error path as an ordinary, named part of the call contract.
- **Explicit Halt Operations:** abrupt execution halts are explicit operations in the realization's library or contract layer, with governance supplied by the appropriate tooling.
- **Tooling-Assisted Routing:** the realization's compiler or Linter helps developers handle and route returned error capsules without making a particular syntax mandatory.

### Library declarations (this module)
- **`CF`** — owner abstraction for generic library methods. Methods attach directly to `CF`; there is no twin abstraction named `IF`, `Break`, `Continue`, or `Return`.
- **Generic methods on `CF`:** `IF`, `ELSE`, `Break`, `Continue`, `Return`, `Halt`. Bodies are [`Scope`](../../math/type-scope/protocol/scope.kh). Conditions for `IF`/`ELSE` are [`Boolean`](../../math/boolean/protocol/boolean.kh). The compiler does not privilege these names ([Compiler → language primitives, not library names](../../computer/compiler/compiler.md#the-compiler-recognizes-language-primitives-not-library-names)).
- **Preferred-form truth branches:** `OnTrue` is a method on [`True`](../../math/boolean/primitive/true.kh); `OnFalse` is a method on [`False`](../../math/boolean/primitive/false.kh). They replace long `CF.IF` spellings when the receiver is a truth value. They are not Boolean algebra connectives and are not composed into `Boolean`.
- **Material IF THEN** belongs under Boolean as [`IMPLIES`](../../math/boolean/protocol/implies.kh) (Abbreviation: Conditional). Process progression is not that operator.

Compiler obligations about driving a body (landing, decision without knowing a library name) belong to [Compiler → flow management](../../computer/compiler/compiler.md#the-compilers-obligation-to-flow-management) and the [Flow Management Model](../../computer/compiler/flow-management.md), not to this library document.

## Library model (from former model.md)

### What the library is for
[Control Flow → Library-Defined Control Flow](control-flow.md#library-defined-control-flow) states that flow constructs are explicit operations over the primitive that groups a branch body, and that the common denominator across realizations is that primitive rather than any particular library. The library's job is therefore to supply the operations; the grammar's job is to supply the primitive; and the organization's job is to choose the library, which [Structured and Unstructured Flow as Libraries](control-flow.md#structured-and-unstructured-flow-as-libraries) places under Linter governance rather than in any grammar.

That division fixes the library's boundary at both ends. It does not decide what a condition holds, because that is the receiver's own contract — [the preferred form](control-flow.md#the-preferred-form-domain-specific-conditional-methods) places the pair's methods on the result type for exactly that reason. It does not decide what an `Error` is, because [The Error](../error/error.md) owns that once and language-independently. What it does decide is when a body runs, which body runs, and where execution lands when a body does not.

### The concepts

#### Branch Scope
A named region of statements that *would* run, held inert until something drives it.

Khayyam realizes this as the `sc` subtype, and [Khayyam → Scope](../../computer/type-scope/type-scope.md) states the property the whole model rests on: a code scope is inert until a library-provided method drives it, because the grammar ships no control-flow keywords or logical operators of its own. The concept is not this library's to define. [Type → Scope — Type as Semantic Boundary](../../computer/type/type.md#scope--type-as-semantic-boundary) counts a namespace boundary, a module-visibility boundary, a package boundary, a transaction's isolation boundary, and a local algorithmic block as realizations of one category, and names "a local algorithmic block (as used by `if`, `loop`, `goto`)" among them. This library attaches to that category; it does not add to it.

The one thing the library must add is the pairing the protocol states and the category does not: [Control Flow → Library-Defined Control Flow](control-flow.md#library-defined-control-flow) separates them when it says a code scope names *what* would run while an explicit control-flow operation decides *when*. Entry into a Scope is therefore a property of the operation that performs it, not of the Scope itself.

**Node.** It has meaning on its own — a scope is nameable, nestable, and referable independently of any operation over it — and it survives the challenge test as an independent concept, though an existing one.

**Collides with** nothing in this module, and **is already declared** as a Type category rather than as anything this module owns.

#### Flow Decision
An explicit operation that decides whether and where execution continues.

This is the one responsibility the protocol assigns that nothing else in this repository currently owns, and it is the concept the library is actually built from. [Control Flow → Library-Defined Control Flow](control-flow.md#library-defined-control-flow) states the same operation four ways — a mid-scope return, a break, a jump, a halt — and treats them as one family, and [Error Propagation](control-flow.md#error-propagation) adds that leaving the normal path because a fallible operation failed is the same thing.

Its one distinguishing property is that it separates *what* from *when*, which is what makes it a concept rather than a synonym for a scope: a Scope is inert and says nothing about its own execution, and a Flow Decision says nothing about what its body contains.

The decision's target is where control lands. That target has exactly two shapes, and the difference is a property of the decision, not a separate concept. A **written target** is named in the operation's own arguments — a scope passed to a branch, a named point passed to a jump. A **derived target** is fixed by the decision's own kind: past the enclosing scope for a break, the next iteration for a continue, past the call for a return. [Modeling → Edge Types](../../../modules/knowledge/modeling/modeling.md#edge-types-and-their-traditional-counterparts) asks whether an edge's role is open-ended; here it is not. Which shape a decision takes is what a signature records, and it is what the library's declarations differ by.

**Node.** It has an independent behavioral boundary — it can be replaced, reasoned about, or governed without any branch body changing — and it survives the challenge test.

**Collides with** `modules/math/logic/conditional.kh`, which declares a `Conditional` abstraction whose Go source block enumerates `Conditional_Then`, `Conditional_ActionAndContinue`, `Conditional_Continue`, `Conditional_Break`, and `Conditional_Return`. Those five are outcomes of a Flow Decision, written as values of one type. This model therefore treats Flow Decision as already claimed by the corpus and introduces no second declaration of it; whether that enumeration is the model concept or an encoding of it belongs to the handoff.

#### Conditional Pair
Two Flow Decisions over one condition, named by two etymologically distinct roots, each carrying an explicit reference to that same condition.

[Control Flow → Two etymologically distinct roots](control-flow.md#two-etymologically-distinct-roots-not-base-plus-negation) fixes the naming because a `Not`-prefix difference is visually subtle for a reader skimming a diff and for an agent reading quickly. [The Generic Form](control-flow.md#the-generic-form-ifelse) fixes the dependency rule: `ELSE` always takes an explicit reference back to the same condition value it pairs with, so the construct carries its dependencies in its own arguments rather than relying on position or surrounding text. Together these make the pair one well-formedness concern rather than two methods that happen to sit together — which is why [Topics to be developed here](control-flow.md#topics-to-be-developed-here) names "the conditional-pair protocol" as a single contract.

The pair has an owner, and the owner is the point at which this repository's three artifacts diverge. [The Preferred Form](control-flow.md#the-preferred-form-domain-specific-conditional-methods) places the pair's methods on the result type, so that the calling code reads as a sequence of named intentions; [Mechanism Summary](control-flow.md#mechanism-summary) then adds that a realization may express boolean and conditional logic through named capsule methods, so the general form and the domain-named form are the same pair with a different owner. `IF`/`ELSE` is the degenerate case in which the owner names no domain and the condition is supplied as an argument.

**Node.** The pair has rules no other concern owns — the two names must be visually distinct, the two branches must reference one condition explicitly, and the branches must be symmetric in structure — and those rules are the contract the protocol has yet to write.

**Owner ruling (2026-11-22):** the four listener concepts belong to Process/Operation. `OnAbsent` and `OnPresent` are declared in `modules/process/operation/protocol/listeners.kh`; `OnFailure` and `OnSuccess` remain in their concept-named files. All four remain separate abstractions. The old commented `(call scope)` sketches were removed because Khayyam currently has no modeled Scope value type or supported signature form for them; the callback signature question remains open.

#### Halt
Ending the current execution without passing through the ordinary path of any Flow Decision before it.

[Error Propagation](control-flow.md#error-propagation) states that abrupt execution halts are explicit operations in the realization's library or contract layer, and [Topics to be developed here](control-flow.md#topics-to-be-developed-here) registers halting semantics as a subject the protocol does not yet hold. It therefore has one settled property — it is an operation, not a grammar form — and no contract.

What already exists around it is owned elsewhere. `modules/computer/runtime/protocol/stack.kh` declares `Stack ab` with `RuntimeStack() (s String)` for the panic-tracing case, and `modules/process/log/panic_handler.kh` holds a Go-draft handler that recovers a halt and turns it into a log event. Whether a halt carries an `Error` and which class of `Error` justifies one is undecided in [The Error's handoff](../error/error.md) and in this protocol's own.

**Node.** It has an independent lifecycle — a halt can end an execution that no Flow Decision would otherwise end — and it enforces rules nothing else owns, once those rules are written.

**Collides with** `protocol/panic-recovery.kh`, which declares `RuntimePanicRecovery cp {}` with no methods and no importer, and with the commented `Execution_Exception` block carrying a `Panic`/`Recover` pair inside `modules/computer/runtime/thread/protocol/thread.kh`.

#### Repetition
Not a concept. The corpus files [`while.kh`](./protocol/while.kh), [`for.kh`](./protocol/for.kh), and [`loop.kh`](./protocol/loop.kh) name three ecosystem forms of one composition, and [Modeling → Domain Decomposition over Aggregate-Root Modeling](../../../modules/knowledge/modeling/modeling.md#domain-decomposition-over-aggregate-root-modeling) holds that aggregation is a consequence of modeling rather than a primitive. A repetition is a Scope plus the Flow Decisions that re-enter it and leave it; it earns no node of its own.

The relation that *does* carry it already exists in this repository, under another name and in another module: `Container_Iteration` in `modules/computer/adt/container/protocol/iteration.kh` hands a `Container_Iterate` abstraction and a start index, and `Iterate` in `modules/computer/adt/container/protocol/iterate.kh` states that iteration stops when the iterate reports an error. A loop body and its enclosing iteration are, in that contract, already one concept and one relation. The library's contribution is a Flow Decision whose derived target is the next iteration and whose other derived target is past the iteration; it is not a second owner of repetition.

### What each concept owns, and what it does not own

**Branch Scope** owns the statements a branch body contains, their nesting, and their name. It does not own when they run, whether they run, or what they mean — [Scope is a boundary, not a trigger](../../computer/type/type.md#scope--type-as-semantic-boundary), and [Khayyam → Scope](../../computer/type-scope/type-scope.md) states the inertness as the reason a library-provided method exists at all.

**Flow Decision** owns when a body runs, which body runs, and where execution lands. It does not own what a condition holds; the receiver's own contract does. It does not own the grammar's lowering; [Khayyam → Scope](../../computer/type-scope/type-scope.md) states that a compiler lowers `sc`-driven branches to internal jumps, and [Compiler → The compiler recognizes language primitives, not library names](../../computer/compiler/compiler.md#the-compiler-recognizes-language-primitives-not-library-names) keeps the compiler from knowing any library name.

**Conditional Pair** owns the well-formedness of the two-branch form: distinct roots, one explicit condition referenced by both members, symmetric branches. It does not own the meaning of the condition — that is the receiver's — and it does not own the enumeration of branch pairs a domain exposes, which [Khayyam → Domain-Specific Containers](../../computer/type/type.md#generics-and-ownership-ambiguity) places on each type that has one.

**Halt** owns ending an execution outright. It does not own the halt's diagnostics, which `RuntimeStack` in `modules/computer/runtime/protocol/stack.kh` serves, nor the halt's observation, which `panic_handler.kh` in `modules/process/log/` serves, nor what an `Error` is.

Three concerns a reader will expect here are owned elsewhere, and the library deliberately does not absorb them:

- **Error identity and error routing.** [The Error](../error/error.md) owns what an error is; [Type Method → Influencing and Influenced Variables](../../computer/type-method/type-method.md) owns the call contract that exposes the error path as an ordinary named output. [Control Flow → Error Propagation](control-flow.md#error-propagation) is explicit that this document is concerned only with how execution continues once an error has occurred.
- **Iteration over a collection.** `Container_Iteration` and `Container_Iterate` own it, stop-on-error included.
- **Blocking, waiting, and scheduling.** `modules/computer/runtime/thread/protocol/scheduler-waiting.kh` and `modules/computer/runtime/protocol/blocking.kh` own them. A Flow Decision may cause a process to stop progressing; that it does so by descheduling is [Concurrency](../process.md#concurrency)'s and the runtime's, not this library's.

### The relations

**A Flow Decision is taken on a Branch Scope.** One decision drives one scope per call; a scope may be driven by any number of decisions, and the same scope text may be driven forward by one decision and backward by another. The direction runs from decision to scope because [The Generic Form](control-flow.md#the-generic-form-ifelse) writes the scope as an argument of the operation, so the dependency runs with the call. This relation already exists in this repository under another name: `Iteration` in `modules/computer/adt/container/protocol/iteration.kh` hands an `Iterate` abstraction the body to run per step, which is the same relation with "iterate" for "drive" and "container" for "loop".

**A Conditional Pair is two Flow Decisions over one condition.** Exactly two members, each naming a distinct root, each taking an explicit reference to the same condition. The direction runs from the pair to its members because the pair's rules constrain them jointly and neither member constrains the other alone. The two relations a pair gives rise to — member to scope — are the relation above, one per member.

**A type may realize a Conditional Pair in place of the generic pair.** Zero or more pairs per type, one per binary interpretation the type's domain has; valid/invalid, found/absent, granted/denied. The direction runs from the type to the pair because the type supplies the condition and the branches name it, not the reverse. [The Preferred Form](control-flow.md#the-preferred-form-domain-specific-conditional-methods) makes this the expected reach and [`IF`/`ELSE`](control-flow.md#the-generic-form-ifelse) the last resort, so a type with a nameable condition should have no generic branch in its source at all.

**A Halt ends the execution every other Flow Decision runs inside.** At most one halt takes effect per execution; no decision resumes it. The direction runs from halt to execution because the execution is what ends.

**A Flow Library realizes Flow Decision, and an organization's Linter governs which library it may use.** One library per project in practice, chosen by governance rather than by grammar, per [Mechanism Summary → Linter Governance over Compiler Dictatorship](control-flow.md#mechanism-summary) and [Linter Governance over Compiler Dictatorship](control-flow.md#structured-and-unstructured-flow-as-libraries). The direction runs from the library to the decision, and the library is replaceable without any branch body changing — which is the property that makes the relation worth modeling at all.

One relation that looks adjacent is not this one. `DispatchEvent` in `modules/process/event/protocol/event-target.kh` transfers an event to a set of listeners; its target is a listener set rather than an execution point, and its direction of transfer does not change where the calling code continues. It is an event-delivery relation, not a Flow Decision.

### The names to use and the names to refuse

**Use `Scope`** for a branch body, and write it as `sc` in Khayyam source. [Type → Scope](../../computer/type/type.md#scope--type-as-semantic-boundary) settles the category and [Khayyam → Scope](../../computer/type-scope/type-scope.md) settles the subtype.

**Refuse `Branch`, `Block`, `CodeBlock`, `Label`, and `labelType`** for it. The first three are new names for a category [Type](../../computer/type/type.md#categories-of-type) already has; the last two are what [`protocol/if.kh`](./protocol/if.kh) currently calls it, and `labelType` names no concept any document defines. [Terminology → The Default Meaning of an Unreferenced Term](../../../modules/knowledge/terminology/terminology.md#the-default-meaning-of-an-unreferenced-term) is what makes refusing them a decision rather than a preference: an unreferenced word carries its ordinary sense, and "label" carries the sense of a jump target, which is a different thing from a branch body.

**Use `Boolean`** for a truth value — `modules/math/boolean/protocol/boolean.kh` — and let a domain-named condition be whatever type the receiver's own contract names.

**Refuse `Condition`, `Predicate`, and `Flag`** as this library's type names, and do not adopt `Status` from the protocol's own example either. [Khayyam → Type Principles Realized](../../computer/type/type.md) states there are no primitive types and that even what other languages write as `bool` is a named capsule, so a type here names a domain concept; `modules/math/boolean/protocol/boolean.kh` already owns the truth-value concept, and a second capsule for it would be the collision [Import Mechanism](../../computer/type-include/type-include.md) calls an architecture error. The protocol writes `Status` and `Bool` as examples of what a caller might pass ([The Generic Form](control-flow.md#the-generic-form-ifelse), [The Preferred Form](control-flow.md#the-preferred-form-domain-specific-conditional-methods)); an example is not a claim on the name.

**Use `Decision` or `Flow` for the operation that changes course**, and `Conditional Pair` for the two-member form, following [Control Flow's own vocabulary](control-flow.md#library-defined-control-flow).

**Refuse `Goto` as the concept's name and keep it only as the spelling of an unstructured jump package.** [Control Flow → Library-Defined Control Flow](control-flow.md#library-defined-control-flow) already names the family "conditionals, loops, jumps, and domain-specific branch methods", and `GOTO` is prior art recorded in that document's changelog rather than a Memar term.

**Use `Halt`**, following [Error Propagation](control-flow.md#error-propagation)'s "Explicit Halt Operations" and its registered topic "Halting semantics".

**Refuse `panic` as a library concept name.** The same changelog records `panic`/`recover` among the ecosystems' answers to a question this protocol answers differently, and an unreferenced `panic` carries Go's meaning rather than Memar's. `Recover` is refused for the same reason and additionally because what observation of a halt means is [the protocol's own open topic](control-flow.md#topics-to-be-developed-here).

**Use `Error`** for a propagated failure and `Iteration` for a traversal, following [`modules/process/error/protocol/error.kh`](../error/protocol/error.kh) and `modules/computer/adt/container/protocol/iteration.kh`. **Refuse `Exception`**, which the same changelog records as rejected, and **refuse `Loop`** in favour of `Iteration`, whose owner is already established in this repository.

**Use `Conditional` for the concept this model calls Flow Decision only if it is filed under this module**; the name already exists in `modules/math/logic/conditional.kh` with a different subject, and [Qualified Names → When qualification cannot separate two declarations](../../../bundles/khayyam/rules/qualified-names/qualified-names.md#when-qualification-cannot-separate-two-declarations) is the rule that governs a name claimed twice.

### What the protocol states that the language does not
The protocol states four things no language document states, and a library written without them would be missing a requirement rather than making a choice.

**A branch is a scope plus a decision, and the two are distinct concerns.** [Control Flow → Library-Defined Control Flow](control-flow.md#library-defined-control-flow) separates what from when. [Type → Scope](../../computer/type/type.md#scope--type-as-semantic-boundary) describes Scope by its naming, visibility, ownership, and isolation rules and says nothing about entry; [Khayyam → Scope](../../computer/type-scope/type-scope.md) records the inertness as the reason a driving method must exist, without saying what driving means.

**A construct carries its dependencies in its own arguments.** [The Generic Form](control-flow.md#the-generic-form-ifelse) requires `ELSE` to name the same condition value `IF` names. No language or toolchain document states this for a branch-shaped construct; it is a protocol rule whose only implementation today is one realization's own reading.

**An error path is a control path, and it must stay visible.** [Error Propagation](control-flow.md#error-propagation) requires every fallible operation to expose its error path as an ordinary named part of the call contract and its tooling to check that the path is handled or routed. [Khayyam → The Grammar Refuses Protocol Semantics](../../computer/khayyam/khayyam.md) declines to say anything about errors at all, so nothing in the language requires the visibility the protocol requires of a library.

**Structured and unstructured flow are equal, and the choice between them belongs to a tool.** [Structured and Unstructured Flow as Libraries](control-flow.md#structured-and-unstructured-flow-as-libraries) states that a jump method is exactly as valid and exactly as unprivileged as a branch pair. The language neither privileges nor forbids either; it simply has neither in its grammar.

### What the language states that the protocol does not
The language states three things the protocol does not carry, and each is a fact a library declaration depends on.

**`return` is a command, not a method.** [Khayyam → Scope](../../computer/type-scope/type-scope.md) states that a compiler of this language lowers `sc`-driven branches to internal jumps and that `return` is an IR marker that must itself end with a line break so it cannot be written as `return 0`. The commands a body may hold are therefore fixed at four — declare, scope, invoke, return — by the JavaScript target's own reading of the grammar in [its target document → The commands a body may hold](../../../bundles/khayyam/targets/js/target.md#the-commands-a-body-may-hold), and no jump appears among them. The protocol calls a mid-scope return an ordinary control-flow operation, which is true of what it does and silent on who declares it; in this realization the grammar declares it and the library does not.

**A method names its parent type and every call writes both groups.** [Khayyam → Declaration and call groups](../../computer/khayyam/khayyam.md#declaration-and-call-groups), with a call on the parent type — `W32.Sum(a, b)(total, err)` — as well as on a variable of it. The protocol's own examples write `IF(isValid, ValidData)` with no owner and no influenced group, and its handoff records that those examples stand in for wherever the owner is declared. A declaration written from those examples as printed would name no parent type.

**A scope may be received as a type-level argument.** [Method → Type-level arguments for `sc` and `mt`](../../computer/compiler/compiler.md#an-argument-position-may-hold-a-variable-or-a-type) admits a `vr`, an `sc`, or an `mt` in a method's influencing group and leaves the spelling of the parameter's type unstated. The protocol assumes the branch-grouping primitive is available to a method that drives it and does not say how the driven scope is typed.

### What the corpus states that neither does
Three things are true of this repository's control-flow corpus and of no document in it.

The two listener pairs are no longer treated as competing names or owners. The owner has placed all four concepts in Process/Operation. Their methodless declarations preserve the concepts; a typed scope callback remains a separate language-contract gap.

**Sixteen files carry sixteen ecosystem spellings; three of them are one relation.** [`protocol/`](./protocol/) holds one file per form a mainstream language offers. Under this model, `case`, `default`, and `else-if` are compositions of Conditional Pair and Flow Decision; `while`, `for`, and `loop` are the one repetition composition; `goto` and `jump` are one written-target decision; `break` and `continue` are derived-target decisions. [File Layout](../../../bundles/khayyam/rules/file-layout/file-layout.md) asks for one abstraction per protocol file and says to split when abstractions are distinct concepts — which is a test this layout passes by construction and not by meaning.

**The one non-empty draft declares three unbound names.** [`protocol/if.kh`](./protocol/if.kh) writes `tp IF mt (self CF) (condition Condition, execute labelType) (err Error) {}` with an inclusion of `modules/process/error/error.kh`, a file whose entire body is inside a `TODO(go-migrate)` comment and which therefore declares no `Error`. Roughly 130 files name the real address, `modules/process/error/protocol/error.kh`; the toolchain handoff records the count and the two files that name the wrong one. Separately, [`protocol/panic-recovery.kh`](./protocol/panic-recovery.kh) declares `RuntimePanicRecovery cp {}` — a capsule with no field, no method, and no importer — and [`protocol/continue.kh`](./protocol/continue.kh) carries only a note about which other languages spell the form.

## Settlements (from former answers.md)

The nine questions formerly tracked against the model handoff, with state as of the current `protocol/` declarations:

1. **Which type owns the forms, and what category is it?** Settled for this repository's Khayyam library: `CF` abstraction; methods attach to it.
2. **What type does a scope parameter take?** Settled: [`Scope`](../../math/type-scope/protocol/scope.kh) (language `sc` / type-scope).
3. **What type does a condition take, and does the generic form take one at all?** Settled: generic form is declared; condition is `Boolean`. Preferred form carries the condition on the receiver (no separate condition argument).
4. **Does a form carry an influenced `err`?** Current declarations do (`Error`). Whether every Flow Decision is fallible remains an open protocol nuance under Error Propagation.
5. **Is material IF THEN / `Conditional` this module's concept?** No — Boolean owns `IMPLIES` (Abbreviation Conditional). Progression (`Break`/`Continue`/`Return`/`Halt`) is this module's.
6. **Which error class justifies a Halt, and does Recovery exist?** Still open.
7. **Where do `OnAbsent`/`OnPresent` and `OnFailure`/`OnSuccess` live?** Settled for presence: Process/Operation. Truth preferred-form: `True.OnTrue` / `False.OnFalse`.
8. **Which type owns the condition's two-branch contract?** Generic pair: `CF`. Preferred pairs: the receiver type that carries the condition.
9. **Is a branch's own driver a jump the library must declare, or the compiler's?** Library methods; compiler must not know library names.

Evidence sections below retain the citation trail that produced the earlier "not answered" readings; where a settlement above supersedes a local "not answered" sentence, the settlement wins.

### Which type owns the forms, and what category is it?
**The repository does not answer this**, and one protocol sentence says so in its own body.

- `modules/process/control-flow/control-flow.md:61` (under [Library-Defined Control Flow](../control-flow.md#library-defined-control-flow)): "Which type owns the forms in Khayyam, and what category that owner has, is open in the [handoff]; until it is settled, the Khayyam examples in this document write the call without its owner and its influenced group, and their `in` lines stand for wherever that owner is declared."
- `modules/process/control-flow/control-flow.handoff.md:7` records four spellings and none decided, and states that the owner raised on 2026-09-28, without deciding, that the forms may sit under `tp CF sc`. `:8` puts the choice to the owner as three options, and `:10` states the consequence: "Until then no module depends on a declaration under that folder, and no form declaration is added there."
- [`README.md:4`](../process.md) restates it where a reader of the folder arrives: "Which type owns its forms, and how they are laid out across files, is open in its handoff."

What the repository does settle is every constraint the decision must satisfy:

- The owner is not restricted to a capsule. `modules/computer/khayyam/khayyam.md` (under [Khayyam → Owner and behavior](../../computer/khayyam/khayyam.md#owner-and-behavior)): "That owner is not limited to capsules (`cp`); a method can be attached to *any* type (`tp`), including an abstraction (`ab`) or even another method (`mt`)" — "wherever a receiver is genuinely warranted".
- The call must name it. `modules/computer/khayyam/khayyam.md` (under [Khayyam → Declaration and call groups](../../computer/khayyam/khayyam.md#declaration-and-call-groups)): "Every method names its parent type in the owner group. The call writes both groups."
- An organization may mandate its own library. `modules/process/control-flow/control-flow.md:130` (under [Mechanism Summary](../control-flow.md#mechanism-summary)): "organizations can configure their Linter to block raw intrinsic jump methods and mandate their own approved control-flow libraries, without changing the protocol." That is a statement about a library and about the governance an organization supplies over it; it is not a statement that one implementation may be replaced by another of a different type, and the protocol states it without conditioning it on the owner's Type category.
- The forms' method names need not repeat the owner. `bundles/khayyam/rules/receiver-method-names/receiver-method-names.md:12` (under [The rule](../../../../bundles/khayyam/rules/receiver-method-names/receiver-method-names.md#the-rule)): "A method that no other file brings in by name keeps the bare name." That rule is advisory by its own [Keep it or drop it](../../../../bundles/khayyam/rules/receiver-method-names/receiver-method-names.md#keep-it-or-drop-it) at `:39`.
- No rule requires one form per type or one form per file. `modules/process/control-flow/control-flow.handoff.md:7`: "No document requires one type per form or one form per file"; `bundles/khayyam/rules/file-layout/file-layout.md:25` (under [What this rule does not claim](../../../../bundles/khayyam/rules/file-layout/file-layout.md#what-this-rule-does-not-claim)): "It does not claim one file equals one capsule or one abstraction".

Each of the two candidates on the table breaks one of this repository's own rules, which is a finding about the candidates and not a choice between them:

- `tp CF sc` is refused by this toolchain as written. `bundles/khayyam/rules/scope-placement/scope-placement.md:12` (under [The rule](../../../../bundles/khayyam/rules/scope-placement/scope-placement.md#the-rule)): "A `sc` declaration appears only inside a method body. A top-level `tp {name} sc { }` is refused by this toolchain with the implementation label `scope-placement`." That rule's own handoff at `:13` states what dropping it would cost: "No document in this repository supplies that, and the honest form of the answer is that an organization dropping the rule also has to supply the meaning" — driven by whom, entered how.
- A Flow abstraction is constrained by the Abstraction-signature rule, quoted under the eighth question below.

**What is missing.** One sentence naming a Type category as the owner of the flow forms in Khayyam. It would sit in `modules/math/type-scope/type-scope.md` or a new topic under `modules/computer/khayyam/` if the answer is a `sc`, and in `modules/process/control-flow/control-flow.md` as a statement about this realization if the answer is an `ab`. `modules/process/control-flow/control-flow.md#library-defined-control-flow` and [`README.md:4`](../process.md) would change with it, and so would the three worked examples at `modules/process/control-flow/control-flow.md:39-57`, `:66-88`, and `:90-118`, which today write an owner-less call.

### What type does a scope parameter take?
**The repository does not answer this.** Three documents touch it and each stops one sentence short.

- The position is admitted. `modules/computer/khayyam/khayyam.md` (under [Type-level arguments for `sc` and `mt`](../../computer/compiler/compiler.md#an-argument-position-may-hold-a-variable-or-a-type)): "A method's influencing group may receive a `vr`, an `sc`, or an `mt`. The compiler distinguishes the three from the callee's signature and performs the behavior that position requires… An `sc` is a code scope: a library method that drives a scope receives that scope here". `modules/computer/khayyam/khayyam.md:131` (under [Scope](../../computer/type-scope/type-scope.md)) repeats it from the grammar's side: "An argument position may be satisfied by a `vr` of the declared type or, for `sc` and `mt`, by the type itself passed as a type-level argument."
- The spelling is unstated, and the toolchain's own reading of that gap is recorded. `bundles/khayyam/targets/js/target.handoff.md:54` (under Ambiguities Resolved): "**What a scope argument's position is.** … What fills that position is settled by nothing in this repository … Which of the two documents misstates the model's state is the owner's to decide rather than this file's".
- The repository's rule catalog does not close it either. `bundles/khayyam/rules/type-as-argument/type-as-argument.md:15` states only that "Type-level arguments for `sc` and `mt` positions that the signature explicitly allows remain valid", and `:24` states only what it "does not claim".

The one declaration in this repository that wrote such a parameter chose a capsule: `bundles/khayyam/targets/js/test/emit.test.ts:15` declares `tp Scope cp {` in the fixture it compiles, and every branch parameter is written `(branch Scope)` at `:23`, `:29`, `:33`, `:35`, and `:39`. The same shape survives as the artifact `bundles/khayyam/targets/js/build/modules/khayyam/targets/js/lib/control-flow.js` and as the stored representation `bundles/khayyam/targets/js/build/.cache/modules_khayyam_targets_js_lib_control-flow.kh.json`. The unit's source is absent from the tree: `bundles/khayyam/targets/js/target.changelog.md:87-88` records "Removed: `targets/js/lib/` — the Khayyam libraries this folder held, and the demo that branched through them."

`modules/process/operation/protocol/listeners.kh` now declares `OnAbsent` and `OnPresent` in Khayyam. Neither declaration has a callback method: the former comments `(call scope)` were not valid Khayyam signatures. `sc` is a code block, not a value type, and the current grammar has no approved way to type such a parameter. The concept placement is settled; the callable scope contract remains open.

**What is missing.** A sentence in `modules/computer/compiler/compiler.md#an-argument-position-may-hold-a-variable-or-a-type`, or in `modules/math/type-scope/type-scope.md`, stating whether a scope parameter's type is written as the grammar's own `sc`, as a named abstraction over scopes, or as a capsule. `modules/math/type-scope/type-scope.md` would change with it, since that section is where the `sc` subtype is declared (`tp {name} sc { ___ }` at `:127`), and `bundles/khayyam/targets/js/target.handoff.md:54` would change only in the half of it that names this disagreement, since that entry already records the position as unsettled.

### What type does a condition take, and does the generic form take one at all?
**The repository does not answer either half.**

On whether the generic form is declared at all:

- Its standing is stated. `modules/process/control-flow/control-flow.md:64` (under [The Preferred Form](../control-flow.md#the-preferred-form-domain-specific-conditional-methods)): "`IF`/`ELSE` are a generic default only — a last resort when no more specific name exists."
- The reach is stated. [`control-flow.md:107`](./control-flow.md#the-relations): "The Preferred Form makes this the expected reach and `IF`/`ELSE` the last resort, so a type with a nameable condition should have no generic branch in its source at all."
- Whether this library declares it is not stated anywhere. `modules/process/control-flow/control-flow.md:37` says only that "A realization may expose a generic conditional abstraction that receives an explicit branch scope", which is permissive and not a requirement, and `modules/process/control-flow/control-flow.md:48` shows a scope passed positionally beside a condition, a shape the language's own rule discourages.

On the condition's type:

- It cannot be a primitive. `modules/computer/khayyam/khayyam.md:206` (under [Type Principles Realized](../../computer/type/type.md)): "**No primitive types**: Khayyam does not have primitive types. Even values that other languages represent as `int`, `bool`, or `string` are wrapped in named capsules (`W32`, `Bool`, `String`)."
- It cannot be a method, because nothing can hold one. `bundles/khayyam/targets/js/target.handoff.md:90` measures it: "The language admits a method in an argument position, and no unit can declare the type that holds one."
- The truth-value concept already has an owner, and it is split. `modules/math/boolean/protocol/boolean.kh:24` declares `tp Boolean ab` composed of `Conjunction`, `Disjunction`, `Logic_Equivalence`, and `Negation`; `modules/math/math.md:26` (under [The number tower](../../../math/math.md#the-number-tower)) states the split: "Truth values follow the same split: the capsule of one truth value (1 for true and 0 for false) is distinct from the concept of Boolean truth."
- In the preferred form there is no condition argument to type, because the receiver carries it. `modules/process/control-flow/control-flow.md:100` reads `saveErr.OnAbsent(PaymentRecorded)` with the example's `tp saveErr vr { StorageError }` Variable Type declaration at `:97`; runtime value binding is outside that declaration syntax.
- The one measured signature wrote a capsule: `bundles/khayyam/targets/js/test/emit.test.ts:12` declares `tp Condition cp {`, used as `(condition Condition)` at `:23`, `:25`, `:29`, `:33`, `:35`, and `:39`. No `.kh` file in the tree declares a `Condition`.

**A conflict, recorded rather than resolved.** [`control-flow.md:123`](./control-flow.md#the-names-to-use-and-the-names-to-refuse) refuses `Condition` as this library's type name and `control-flow.handoff.md:18` records that refusal as Decided, on the ground that a type here names a domain concept and `modules/math/boolean/protocol/boolean.kh` already owns the truth-value concept. The only measured realization of a generic conditional in this repository names a capsule `Condition`. Neither side is a document claim about the protocol: one is a naming decision in a Draft model, the other a build product of a unit whose source is absent. If a ruling adopts a capsule named `Condition`, then [`control-flow.md`'s names section](./control-flow.md#the-names-to-use-and-the-names-to-refuse) and the handoff entry above it must both change together.

**What is missing.** A sentence stating whether `modules/process/control-flow/` declares the generic form, and, if it does, which named type its condition parameter takes. It cannot be written before the owner question is settled, because the owner and the parameter's type are one signature.

### Does a form carry an influenced `err`?
**The repository does not answer this.** The requirement it states is conditional on the operation being fallible, and nothing states that deciding to run a body is fallible.

- `modules/process/control-flow/control-flow.md:143` (under [Error Propagation](../control-flow.md#error-propagation)): "**Visible Error Paths:** every fallible operation exposes its error path as an ordinary, named part of the call contract." The sentence before it, at `:141`, gives the realization its choice of form and puts the check on tooling: "the realization may express it as an output value, a result type, or another explicit mechanism, and its tooling checks that the path is handled or routed".
- The same section disclaims the question at `:139`: the document "is concerned only with how execution continues once [an error] has occurred."
- The process layer declines to decide what a failure of a decision does. `modules/process/process.md` (under [Failure](../../process.md#failure)): "a failure may result in another attempt, a request for human intervention, a pending state, compensation, cancellation, an alternative path, a partial but valid outcome, or termination — rollback is only one possible response among these." Under [Cancellation](../../process.md#cancellation): "A process may be cancellable, but cancellation is not synonymous with rollback."
- A search of `docs/` for `fallible` returns two sentences in the Control Flow protocol (`:139` and `:143`), one in [The Error](../../error/error.md) at `:11` that defines `Error` as what a fallible operation returns, and the arithmetic discussion at `modules/math/type-variable/type-variable.md:18`. Nothing anywhere says a branch decision can fail.

Four witnesses disagree, and none of them is a ruling:

- [`modules/process/control-flow/protocol/if.kh:6`](../protocol/if.kh) writes `(err Error)`.
- `OnAbsent` and `OnPresent` are now declared in [`modules/process/operation/protocol/listeners.kh`](../operation/protocol/listeners.kh); no callback method or error result is yet modeled.
- `modules/process/control-flow/control-flow.md:44-56` and `:68-88` write no influenced group at all on their `IF`/`ELSE` examples, which `modules/process/control-flow/control-flow.md:61` explains as a consequence of the owner being unsettled.
- The one measurement writes an empty influenced group on every branch: `bundles/khayyam/targets/js/test/emit.test.ts:23`, `:29`, `:33`, `:35`, and `:39` all end in `()`, and the only non-empty influenced group in that unit is `:25`, `(reversed Condition)` on `Revise`.

The target handoff's former statement that method parameters are not writable slots because a body binds them with standalone `vr` syntax no longer describes Khayyam. A Variable Type declaration (`tp Name vr { Parent }`) declares a Type, while method parameter names and runtime references have separate contracts. The Method module specifies reference passing; the JavaScript target's cell representation is one lowering. If a fallible operation must expose its error, whether that error belongs in the influenced group remains a protocol question, independent of the old slot explanation.

**A conflict, recorded rather than resolved.** `modules/process/control-flow/control-flow.md:143` requires the error path of every fallible operation to be visible, while the measured signature at `bundles/khayyam/targets/js/test/emit.test.ts:23` exposes none. Both cannot be right unless the protocol's sentence is read as not reaching a branch, which is precisely what the protocol does not say.

**What is missing.** A sentence in `modules/process/control-flow/control-flow.md#error-propagation` stating whether a Flow Decision is a fallible operation. Its answer determines the result contract of [`protocol/if.kh:6`](../protocol/if.kh); the listener abstractions currently declare no callback methods or error results. If a decision can fail, `modules/process/error/error.md#multi-cause-returns` must say which class a failed decision returns, since it currently distinguishes only the one-cause case from the multi-cause case.

### Is `Conditional` in `modules/math/logic/conditional.kh` this module's concept?
**The repository does not answer this**, and no document in it defines the declaration.

- [`modules/math/logic/conditional.kh:4`](../../../math/logic/conditional.kh) declares `tp Conditional ab`, with no method and no `in` line. The enumeration is inside the `TODO(go-migrate)` comment at `:6-22`: `Conditional_Unset`, `Conditional_Then`, `Conditional_ActionAndContinue`, `Conditional_Continue`, `Conditional_Break`, `Conditional_Return`.
- The declaration is not orphaned. [`modules/math/logic/conditional.observers.kh:3,5,6`](../../../math/logic/conditional.observers.kh) includes it and declares `tp Observer_Conditional ab` with `tp GetConditional mt (self Observer_Conditional) () (c Conditional)`. Whatever happens to `Conditional` happens to this too.
- A second declaration of the Flow Decision concept would be an architecture error. `modules/computer/khayyam/khayyam.md:62` (under [Type Inclusion (`in`)](../../computer/type-include/type-include.md)): "**Name collision is an architecture error, not a language disambiguation problem.**" The rule that applies it names the case and its answer: `bundles/khayyam/rules/qualified-names/qualified-names.md:23`, under [When qualification cannot separate two declarations](../../../../bundles/khayyam/rules/qualified-names/qualified-names.md#when-qualification-cannot-separate-two-declarations), "One concept declared twice … its answer is one declaration that the other module includes, not a second name … Which module keeps the declaration is a question of which one owns the concept, and it is not answered by naming."
- The former narrow membership rule has been corrected. `modules/math/math.md#realization-membership` now places mathematical objects, structures, relations, and operations under Math, with child modules owning their identities. That establishes the category boundary but does not decide whether this declaration models a mathematical conditional or a process branch.
- No `.kh` file under `modules/` declares a method named for a `Conditional`, and no document under `docs/` uses the word as a Memar concept; the search returns only the protocol's own `IF`/`ELSE` vocabulary and unrelated prose about conditionals in the general sense.

**What is missing.** A sentence naming the subject of [`modules/math/logic/conditional.kh`](../../../math/logic/conditional.kh). The category rule no longer excludes it by kind: mathematical logic belongs to Math. Its retained Go enumeration names `Break`, `Continue`, and `Return`, which are process-control outcomes, so the abstraction still needs a contract that distinguishes the logical relation from the actions a realization takes.

### Which error class justifies a Halt, and does Recovery exist?
**The repository does not answer this.** Two documents hold the facts a ruling would need and neither connects them.

- The halt is an operation in the realization's layer. `modules/process/control-flow/control-flow.md:144`: "**Explicit Halt Operations:** abrupt execution halts are explicit operations in the realization's library or contract layer, with governance supplied by the appropriate tooling."
- The topic is registered in the protocol and not yet developed there. `modules/process/control-flow/control-flow.md:152`, under [Topics to be developed here](../control-flow.md#topics-to-be-developed-here): "**Halting semantics** — abrupt control transfer (`PANIC()`-family behavior) as an ordinary method call, its contract, and its relationship to error propagation".
- The error classes exist and are unrelated to halting as written. `modules/process/error/error.md:56-67`, under [Optional capability interfaces](../../error/error.md#optional-capability-interfaces), gives `Internal` as "caused by this process's own logic, not the caller's input", `Temporary` as "retrying later may succeed", and `Timeout`, then states at `:67` that "`Internal`, `Temporary`, and `Timeout` are independent dimensions — an error may be any combination of them, or none", framed as letting infrastructure "reason about a *class* of errors". Nothing in that section connects a capability to a control path.
- The owner's position is recorded as a position. `modules/process/control-flow/control-flow.handoff.md:13`: errors "**temporary and outside the program's control** (e.g. momentary memory unavailability) warrant abrupt halting (panic-class behavior), while input-validation failures return errors addressed to the caller", and the entry closes "the temporary/uncontrollable criterion is the owner's working position to evaluate, not a decided rule".
- Neither process concept decides it. `modules/process/process.md#failure` lists termination as one of several possible responses and `modules/process/process.md#cancellation` states that cancellation "does not necessarily mean that every effect already produced by the process should be removed".
- Whether a halt carries an `Error` at all is unstated, and it is the prior question: nothing in `modules/process/error/error.md` mentions halting, and nothing in `modules/process/control-flow/control-flow.md` says the halt's argument is an error.

On Recovery, the repository holds no concept and two names. [`modules/process/control-flow/protocol/panic-recovery.kh:3`](../protocol/panic-recovery.kh) declares `tp RuntimePanicRecovery cp {` with no field, no method, and no importer. [`modules/computer/runtime/thread/protocol/thread.kh:31-33`](../../../computer/runtime/thread/protocol/thread.kh) carries the whole thing commented out — `// type Execution_Exception interface {` / `// 	Panic(e Event)` / `// 	Recover() (e Event)` — with the author's own question in the comment above at `:30`: "TODO::: Is it good idea to have these logics? Why not just Errors??". The diagnostics belong elsewhere: [`modules/computer/runtime/protocol/stack.kh:5,8`](../../../computer/runtime/protocol/stack.kh) declares `tp Stack ab` and `tp RuntimeStack mt (self Stack) () (s String)` under the comment "if log need to trace, specially in panic situation", and [`modules/process/log/panic_handler.kh`](../../log/panic_handler.kh) is a Go-draft `PanicHandler` that recovers a halt and turns it into a log event. [`control-flow.md:131`](./control-flow.md#the-names-to-use-and-the-names-to-refuse) refuses the name `Recover` and says why: what observation of a halt means "is [the protocol's own open topic]".

**What is missing.** `modules/process/control-flow/control-flow.md` must gain the halting-semantics topic it registers at `:152`, and that topic must say which of the three dimensions at `modules/process/error/error.md:56-67` conditions a halt, and whether a Halt carries an `Error` at all. If it names `Temporary`, then `modules/process/error/error.md` needs a sentence connecting a capability to a control path, because that section currently states the capabilities as opt-in per concrete error and says nothing about what any consumer may do with one. If observation of a halt is a concept, its owner is this module's question and the answer would need `modules/process/log/panic_handler.kh` and `modules/computer/runtime/protocol/stack.kh` to point at it.

### Where do `OnAbsent`/`OnPresent` and `OnFailure`/`OnSuccess` live, and under what name?
**The repository does not answer this.** It answers which of the protocol's two questions is prior, and it answers that holding both candidates at once is what the language's collision rule forbids.

- **Resolved by the owner:** all four concepts remain, and their home is Process/Operation. `OnAbsent` and `OnPresent` are in [`listeners.kh`](../operation/protocol/listeners.kh); `OnFailure` and `OnSuccess` remain in [`on-failure.kh`](../operation/protocol/on-failure.kh) and [`on-success.kh`](../operation/protocol/on-success.kh). Their callback signatures are still unmodeled.
- The precedence is stated. `modules/process/control-flow/control-flow.handoff.md:15-17`: "Should the success/failure pair live on the Error abstraction or on a shared abstraction? … Not yet decided. Next: resolve before finalizing the pair naming." `:19-21`: "No final naming choice between the candidate pairs … Next: decide alongside the shared-abstraction question above." The placement question is prior by its own text.
- A shared abstraction has a cost already recorded. `modules/process/control-flow/control-flow.handoff.md:23-24`: "if the shared-abstraction approach is chosen, how does it interact with [Type Abstraction]'s rejection of default implementations? Each implementing capsule would need its own Explicit Delegation Verification line to a shared internal implementation, to avoid duplicating the same check logic across every implementer without resorting to inheritance." The rejection it names is at `modules/computer/khayyam/khayyam.md` under [Rejection of Default Implementations](../../computer/type-abstraction/type-abstraction.md).
- The sources cannot keep both. `modules/computer/khayyam/khayyam.md:62`: a file needing both "has no `as` alias syntax", and the correct fix is "a root-cause redesign so that one abstraction is the single owner of that concept".
- The protocol itself points away from the error-specific spelling. `modules/process/control-flow/control-flow.md:29` frames the presence/absence candidate as "built around the presence/absence behavior a type may expose as a contract term", citing `modules/computer/memory/memory.md#absence-is-a-types-contract-not-a-universal-machine-condition` — a different document claiming the concept. `:120` states the naming convention for "such presence/absence or success/failure branch pairs is still an open question".

**Preferred-form truth branches are declared.** `OnTrue` lives on [`True`](../../../math/boolean/primitive/true.kh); `OnFalse` on [`False`](../../../math/boolean/primitive/false.kh). They are not composed into `Boolean`. The Error protocol's worked example that wrote `yes.OnTrue` / `yes.OnFalse` on a `Boolean`-typed variable is therefore the wrong receiver for the preferred form — the receiver should be a truth value (`True`/`False`), not the Boolean algebra abstraction.

**What is missing.** A ruling on the shared abstraction, then a name. `modules/process/control-flow/control-flow.md` under [Candidates for the success/failure branching pair](../control-flow.md#candidates-for-the-successfailure-branching-pair) would change, as would the `Boolean` abstraction's method set if `OnTrue`/`OnFalse` are to be the pair, and `modules/process/error/error.md:80-81` would have to be written against whatever that set becomes. One of the three `.kh` files then moves or is deleted; `modules/computer/khayyam/khayyam.md:62` and `bundles/khayyam/rules/qualified-names/qualified-names.md:23` are the two rules that decide which.

### Which type owns the condition's two-branch contract — a Type, a Flow Library, or neither?
**The repository does not answer this**, and one rule it does state makes the question harder than the handoff records.

- An organization may mandate its own library, and the protocol states that about a library. `modules/process/control-flow/control-flow.md:130`: "organizations can configure their Linter to block raw intrinsic jump methods and mandate their own approved control-flow libraries, without changing the protocol." That is a statement about a library and about the governance an organization supplies, and the protocol states it without conditioning it on the owner's Type category. `modules/knowledge/modeling/modeling.md:397`, under [Extensible Behavior Belongs to Pluggable Modules](../../../../modules/knowledge/modeling/modeling.md#extensible-behavior-belongs-to-pluggable-modules), gives the general form: "a concern's model should expose attachment points for pluggable Modules rather than growing new fields or branches to absorb every variation one might need", and `modules/knowledge/modularity/modularity.md` under [Pluggable Behavior](../../../knowledge/modularity/modularity.md#pluggable-behavior) defines what that is: "A Module may expose relationships through which independently modeled Modules can attach behavior to it."
- Any Type can carry the methods. `modules/math/type/type.md:191` makes Scope a fourth Type category beside Capsule, Method, and Abstraction, and `modules/computer/khayyam/khayyam.md` admits a method on any of them.
- The constraint that decides it is an Abstraction's signature. `modules/computer/khayyam/khayyam.md`, under [What You Cannot Do](../../computer/type-abstraction/type-abstraction.md): "You **cannot** use a capsule type as an argument or return type in an abstraction's method signature — only other abstractions are allowed, ensuring the specification remains implementation-agnostic."

The protocol requires the pair to reach the branch body and does not require it to name a scope. `modules/process/control-flow/control-flow.md:59` states that "`ELSE` always takes an explicit reference back to the same condition value it pairs with; the construct carries its dependencies in its own arguments rather than relying on position or surrounding text. A realization **may** express that rule through named scopes, explicit closures, or another mechanism with the same observable dependency boundary", and `:37` says a realization "**may** expose a generic conditional abstraction that receives an explicit branch scope" — permissive in both places. What the protocol fixes is the observable dependency boundary, and it names three mechanisms for reaching it. What a member of an Abstraction-declared pair must name follows instead from the language: a branch scope in Khayyam is the `sc` subtype — `modules/computer/khayyam/khayyam.md:127` declares it as `tp {name} sc { ___ }` — `modules/math/type/type.md:191` puts the five Type roles on one level with "none is nested inside another as a subtype", and `modules/computer/khayyam/khayyam.md` admits only abstractions in an abstraction's signature. The owner's ruling of 2026-10-02 confirms that rule on the ground that a code scope is an implementation rather than an abstraction ([`bundles/khayyam/targets/js/sc-in-signature.md:10`](../../../../bundles/khayyam/targets/js/sc-in-signature.md)), so an Abstraction-declared conditional pair has no way to name the scope it receives — a limit the language and the owner put in place, not a shape the protocol compels, and the eighth question and the second are one problem rather than two.

The measured shape satisfies `modules/computer/khayyam/khayyam.md` by making the owner a capsule: `bundles/khayyam/targets/js/test/emit.test.ts:18-20` puts `IF` and `ELSE` inside `tp Flow cp {`, and the abstractions' own contract methods at `:27-33` are satisfied by that capsule's methods at `:35-43`. What that costs is stated by the language rather than by the protocol: a call names its owner type in the owner group (`modules/computer/khayyam/khayyam.md`), and this target resolves a call by the receiver's declared type and refuses one whose receiver is an abstraction — `bundles/khayyam/targets/js/target.md:58`, under [The three kinds of body-less method](../../../../bundles/khayyam/targets/js/target.md#the-three-kinds-of-body-less-method): "No artifact carries one, and a call whose receiver is typed as an abstraction is refused where it stands" — so an organization's own implementation of a capsule-owned library reaches the program only by changing the call sites that name the capsule. What `modules/process/control-flow/control-flow.md:130` states is that an organization may configure its Linter to mandate its own approved control-flow libraries; that is a claim about a library and about governance, and the protocol states it without conditioning it on the owner's Type category.

**What is missing.** `modules/process/control-flow/control-flow.md` must gain the conditional-pair topic it registers at `:150` — "the contract a well-formed conditional method pair must satisfy: how the condition is evaluated, whether the two branches are symmetric, how the receiver's state is read, and how the pair relates to the presence/absence abstraction family" — and that topic must say what the pair's well-formedness is. What it need not say is that a member names a scope: the dependency boundary it must preserve is already stated at `:59`, and the mechanism that realizes it is named there as three. Whether an Abstraction may own such a pair is a language question the language has answered — `modules/math/type-abstraction/type-abstraction.md` states the rule as it stands, and the ruling of 2026-10-02 confirms it — so a change there is a language change the owner would have to ask for rather than a dependency this topic waits on. What the first declaration does wait on is the owner question at `modules/process/control-flow/control-flow.handoff.md:8` and the spelling of the scope parameter, and it is why the first, second, third, seventh, and ninth questions cannot be answered independently of each other.

### Is a branch's own driver a jump the library must declare, or the compiler's?
**The repository does not choose for this library**, and one protocol sentence excludes the compiler from holding it. What the repository answers is that the jump cannot be a grammar form, that a host mechanism beneath a library jump is the language's own FFI form, and that the protocol deliberately leaves the packaging to the realization.

- The jump is the compiler's lowering, not the branch's grammar. `modules/computer/khayyam/khayyam.md:130` (under [Scope](../../computer/type-scope/type-scope.md)): "There is no `goto` keyword: a compiler of this language lowers `sc`-driven branches to internal jumps, and `return` is an IR marker that must itself end with a line break so it cannot be written as `return 0`."
- The compiler may not hold a library's jump. `modules/computer/compiler/compiler.md` under [The compiler recognizes language primitives, not library names](../../../computer/compiler/compiler.md#the-compiler-recognizes-language-primitives-not-library-names): "It does not treat library-provided operations as intrinsics because they are common, useful, or imported from a privileged package. Framework control-flow methods, numeric helpers, and lifecycle hooks are ordinary library code."
- The form a library jump takes is settled by the language. `modules/computer/khayyam/khayyam.md`, under [Body-bearing and body-less declarations](../../computer/khayyam/khayyam.md#body-bearing-and-body-less-declarations): "When the receiver is a concrete capsule (`cp`), a body-less method signals to the compiler that the implementation will be provided externally during the linking phase"; `:79` gives the other case, the contract form on an `ab`, where "The implementation is provided by each capsule that implements the abstraction".
- The protocol permits all three packagings and names one as the common denominator. `modules/process/control-flow/control-flow.md:32`: "A realization may package these operations as library methods, compiler intrinsics, or another explicit mechanism … Across realizations, the common denominator is the branch-grouping primitive, not how a particular library or compiler drives it." `:124` says a realization "can provide low-level compiler-intrinsic jump methods for repetition and use its collection-iteration contract", and `:134` makes a jump "exactly as valid, and exactly as unprivileged, as an `IF`/`ELSE` pair", governable by a Linter rather than the grammar.
- The one measurement declared it, as a body-less method on a concrete capsule. `bundles/khayyam/targets/js/test/emit.test.ts:23` reads `tp Drive mt (self Flow) (condition Condition, branch Scope) ()` with no body; the stored representation at `bundles/khayyam/targets/js/build/.cache/modules_khayyam_targets_js_lib_control-flow.kh.json` records it as `"kind":"supplied"`; the two conditional methods are built on it at `bundles/khayyam/targets/js/test/emit.test.ts:35-43`.
- What the host supplies under it was stated at the time. `bundles/khayyam/targets/js/target.changelog.md:113` records that the hosts "supply the jump, a condition the other way, and what a text can be asked, and nothing that decides what a branch means", and `:124` records that "A JavaScript implementation of the branch library was not kept … the answer is a Khayyam library, and only the jump under it comes from the host."
- That unit is gone. `bundles/khayyam/targets/js/target.handoff.md:89` names "the jump this target's control-flow unit is built on", and `bundles/khayyam/targets/js/target.changelog.md:87-88` records the folder's removal, so what remains of it is a build product under `bundles/khayyam/targets/js/build/`.

**What is missing.** A sentence in `modules/process/control-flow/control-flow.md` saying whether Memar's own library declares the jump, because the protocol states the choice is the realization's and this repository is one realization (`modules/README.md` under [Where implementations live](../../../process.md#where-implementations-live)). Given `modules/computer/compiler/compiler.md#the-compiler-recognizes-language-primitives-not-library-names`, declaring it is what remains. The declaration form then follows from the first question rather than from this one: a body-less method is FFI only on a capsule (`modules/computer/khayyam/khayyam.md-80`), and a body-less method on an abstraction carries no implementation at all, which `bundles/khayyam/targets/js/target.md:58` shows the toolchain refusing at the call site.

### The conflicts the evidence shows
One, recorded rather than resolved.

1. **The `Condition` type name.** [`control-flow.md:123`](./control-flow.md#the-names-to-use-and-the-names-to-refuse) and `control-flow.handoff.md:18` refuse the name; `bundles/khayyam/targets/js/test/emit.test.ts:12` writes `tp Condition cp {` in the only realization measured. Neither is a protocol claim. The refusal rests on `modules/computer/khayyam/khayyam.md:206` and on `modules/math/boolean/protocol/boolean.kh:24`, both of which the measurement also rests on, in the sense that a capsule named `Condition` and an abstraction named `Boolean` are two different declarations of two different things and only one of them can be the condition type.

### What the repository's own files declare
The declarations below are in the tree as they stand. Every one of them is the whole of what its file holds.

- `modules/process/operation/protocol/listeners.kh:3,5` — `tp OnAbsent ab` and `tp OnPresent ab`. No method and no `in`.
- `modules/process/operation/protocol/on-failure.kh:3` — `tp OnFailure ab`. No method, no `in`.
- `modules/process/operation/protocol/on-success.kh:3` — `tp OnSuccess ab`. No method, no `in`.
- `modules/math/logic/conditional.kh:4` — `tp Conditional ab`. No method, no `in`; the Go enumeration is inside a `TODO(go-migrate)` comment at `:6-22`.
- `modules/math/logic/conditional.observers.kh:5-6` — `tp Observer_Conditional ab` and `tp GetConditional mt (self Observer_Conditional) () (c Conditional)`, including `Conditional` from the file above.
- `modules/math/boolean/protocol/boolean.kh:24` — `tp Boolean ab { Conjunction Disjunction Logic_Equivalence Negation }`, whose four methods at `:16`, `:18`, `:20`, and `:22` are the only members any file gives it.
- `modules/computer/adt/container/protocol/iteration.kh:16,18` — `tp Container_Iteration ab` and `tp Iteration mt (self Container_Iteration) (startIndex Container_ElementIndex, iterator Container_Iterate) (err Error)`. This is the repetition relation [`control-flow.md:83`](./control-flow.md#repetition) reuses, already carrying an `Error` output.
- `modules/computer/adt/container/protocol/iterate.kh:10,13` — `tp Container_Iterate ab` and `tp Iterate mt (self Container_Iterate) (index Container_ElementIndex, el Container_Element) (err Error)`, under the rule at `:12`: "In each iteration if err != nil, iteration will be stopped".
- `modules/process/control-flow/protocol/if.kh:6` — `tp IF mt (self CF) (condition Condition, execute labelType) (err Error) {}`, the folder's only non-empty method, with an `Error` inclusion at `:3` naming a path that declares nothing (see below).
- `modules/process/control-flow/protocol/panic-recovery.kh:3` — `tp RuntimePanicRecovery cp {}`, an empty capsule with no importer.
- `modules/computer/runtime/protocol/stack.kh:5,8` — `tp Stack ab` and `tp RuntimeStack mt (self Stack) () (s String)`, for panic tracing.
- Of the sixteen files under [`protocol/`](../protocol/), thirteen carry only the licence header; [`continue.kh:3-4`](../protocol/continue.kh) carries a note about which other languages spell the form and no declaration; [`panic-recovery.kh`](../protocol/panic-recovery.kh) declares the empty capsule above; [`if.kh`](../protocol/if.kh) is the one file that declares a method.

One of those inclusions is a dead claim, measured rather than argued: [`protocol/if.kh:3`](../protocol/if.kh) reads `tp Error in "modules/process/error/error.kh"`, and `bundles/khayyam/khayyam.handoff.md` records that this file "is a Go source whose whole body sits inside a `TODO(go-migrate)` comment, so it declares nothing", that "**Two files name it**, not one: `modules/process/control-flow/protocol/if.kh:3` and `main.kh:3`", and that "About 130 name `modules/process/error/protocol/error.kh` … which one does declare `Error`".

### Where the documents are silent
Each item names the document and section that would have to carry the missing sentence, and the other document that would change with it.

1. `modules/computer/compiler/compiler.md#an-argument-position-may-hold-a-variable-or-a-type` admits a scope in an influencing group and does not say how the parameter's type is written. `modules/math/type-scope/type-scope.md` would change with it, since that section declares the `sc` subtype at `:127`.
2. `modules/math/type-abstraction/type-abstraction.md` admits only Abstractions in an Abstraction's signature, and the owner's ruling of 2026-10-02 confirms that a code scope is an implementation rather than an abstraction, so no spelling reaches a scope from an Abstraction-owned signature. Either that section says so of a Scope as well, or `modules/math/type-scope/type-scope.md` states that the `sc` subtype may be written in a signature. `modules/computer/compiler/compiler.md#an-argument-position-may-hold-a-variable-or-a-type` is the third document that would carry the answer, since it is where the influencing group's forms are enumerated.
3. `modules/process/control-flow/control-flow.md#library-defined-control-flow` names no owner for the forms, and its own handoff at `:8` puts the choice to the owner. `modules/math/type-method/type-method.md` would not change, but `modules/process/control-flow/control-flow.md`'s three examples and [`README.md:4`](../process.md) would.
4. `modules/process/control-flow/control-flow.md#error-propagation` requires a visible error path for every fallible operation and does not say whether a branch decision is one. `modules/process/process.md#failure` would not change — it already declines to decide — but `modules/process/error/error.md#multi-cause-returns` would have to say which class a failed decision returns if the answer is yes.
5. `modules/process/control-flow/control-flow.md#topics-to-be-developed-here` registers the conditional-pair contract and the halting semantics and holds neither. `modules/process/error/error.md#optional-capability-interfaces` would change if the halting topic names one of its three dimensions; `modules/math/logic/conditional.kh` still needs a contract that separates logical conditionality from process-control outcomes.
6. `modules/math/math.md#realization-membership` now makes mathematical subject matter the placement criterion. The remaining question is whether `Conditional` states a mathematical relation, process behavior, or both; if both, those contracts need separate owners.
7. `modules/process/error/error.md:80-81` calls `OnTrue`/`OnFalse` on a `Boolean` that [`modules/math/boolean/protocol/boolean.kh:24`](../../../math/boolean/protocol/boolean.kh) does not declare them on. Either that abstraction's method set gains the pair, or the example is written against something that declares it.

### Implications
If the questions above are answered in the direction their evidence points, four things follow that no session has yet recorded.

- The first declaration in this module cannot be an Abstraction, because a member of the pair has to reach the branch body and no Abstraction may name one — a limit `modules/computer/khayyam/khayyam.md` states and the owner's ruling of 2026-10-02 confirms on the ground that a code scope is an implementation rather than an abstraction. It is not a shape `modules/process/control-flow/control-flow.md` compels: `:37` and `:59` both say a realization *may* express the dependency boundary, `:59` naming named scopes, explicit closures, and another mechanism as the ways to do it. The scope parameter's type is therefore still the critical path rather than a detail of one signature, because the pair must reach the scope by some mechanism and the language names none — and it is why the first and the eighth questions are the same decision wearing two hats.
- If the owner is a concrete capsule, an organization's own library cannot be mandated without the call sites changing, because a call names its owner type (`modules/computer/khayyam/khayyam.md`) and this toolchain resolves a call by the receiver's declared type and refuses an abstraction-typed receiver (`bundles/khayyam/targets/js/target.md:58`). That cost is the language's and the toolchain's. What `modules/process/control-flow/control-flow.md:130` states is that an organization may configure its Linter to mandate its own approved control-flow libraries, which is a claim about a library and about governance and is not conditioned on the owner's Type category. The measured shape at `bundles/khayyam/targets/js/test/emit.test.ts:18-20` is the capsule shape.
- Three of the four declarations a conditional pair needs already exist in two other modules and one in a third. Under `modules/computer/khayyam/khayyam.md:62` and `bundles/khayyam/rules/qualified-names/qualified-names.md:23` one declaration survives and the others are deleted or moved, so the placement ruling is a change to files this module does not own — the propagation `control-flow.handoff.md:87` already names as unexamined.
- The sources in this folder cannot be a starting point. [`protocol/if.kh:6`](../protocol/if.kh) binds three names that no declaration in this repository provides, and its `Error` inclusion at `:3` names a path that declares nothing; whichever question is answered first, that file is superseded by it rather than by this document.
