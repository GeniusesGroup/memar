---
Title: "Control Flow"
Labels: Draft
Start Date: 2026-06-29
ID: 495215
---
# Control Flow
Control flow determines when execution enters a scope and where it continues. The realization supplies the mechanism. A scope describes the body independently of the decision that drives it.

## Library-Defined Control Flow
A decision may name its destination explicitly or derive it from its kind. The distinction matters when reasoning about which enclosing execution continues.

## The Generic Form: IF/ELSE
A pair of branches refers to the same condition. Both branches receive a scope and report failure of executing that scope under the realization's error contract. Their ordering alone cannot establish that they belong together. The generic contract is in [Control Flow](protocol/cf.kh).

## The Preferred Form: Domain-Specific Conditional Methods
When a receiver owns the condition, its methods can name the relevant alternatives directly. A successful invocation and the presence of a value are different conditions. An error occurrence cannot supply the receiver for the successful case. A domain result can expose branches when its contract establishes the outcome.

## Two etymologically distinct roots, not base-plus-negation
Choose branch names whose meanings are readily distinguishable when scanning a call. A small negation prefix is easy to overlook.

## Flow Decision
A decision controls execution of a scope or the continuation point. The scope itself does not decide when it runs.

## Repetition
Repeated execution combines a body with decisions to continue or leave it. A collection owns the meaning of its traversal and the conditions under which it stops.

## Halt
An abrupt halt ends the current execution outside its ordinary continuation. Observation and recovery belong to the realization's runtime contract.

## Error Propagation
A fallible operation exposes its error path in its call contract. The caller handles or routes that path. Failure while executing a branch is separate from the condition that selected it.

## Structured and Unstructured Flow as Libraries
A realization can provide structured branches and explicit jumps over the same execution primitives. Project governance may restrict which forms are used.

## Mechanism Summary
The realization determines how a decision drives a scope. Tooling can check the routing of errors and the use of permitted flow constructs.

## The Names to Use and the Names to Refuse
A scope names a body. A truth value belongs to the Boolean domain. A decision changes execution. Keep these concepts distinct when naming a realization.

## The Relations
A decision receives the scope it may drive. A condition-specific receiver supplies the condition for its own branches. The compiler recognizes language primitives independently of library method names.

## Topics to Be Developed Here
The runtime contract determines what can be observed or recovered after an abrupt halt.
