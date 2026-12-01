---
Title: "Method in Khayyam"
Start Date: "2026-07-28"
ID: "495900"
---
# Method in Khayyam

## Abstract
This document specifies Khayyam's callable behavior and how it composes. It covers the mechanical grammar of the method signature itself (`tp {name} mt (self {owner}) (influencing variables...) (influenced variables...) { ___ }`, pass-by-reference, parenthesized separation, static-vs-instance invocation, body-less methods for FFI/contracts) — including why Khayyam rejects the traditional "arguments"/"return values" (input/output) framing in favor of naming what a variable actually does in a given call: an **owner**, an **influencing variable** (what influences the call), or an **influenced variable** (what the call influences). It then covers two design decisions built on top of that grammar: no dedicated `fn`/`func` keyword — a "function" is structurally just a method (`mt`), which any type may own; and no expression chaining — every intermediate result requires an explicitly declared, named variable. Both are expressions of the same underlying commitment: nothing about how behavior is declared, dispatched, or sequenced should be implicit or syntactically shortcut-able.

This document's examples frequently use a capsule as the method's owner, since capsule mechanics (field privacy, Sovereign Encapsulation) are the richest to illustrate. Where the owner specifically is a capsule, this document depends on the capsule model specified in [Encapsulation in Khayyam](../encapsulation/encapsulation.md), which references this document back for the signature mechanics it no longer restates. (See [Method Structure](#method-structure) for the full range of types a method can be attached to.)

For the mechanical spec, start with [Method Structure](#method-structure) below; for why a seemingly free-standing function still needs an owner, see the worked example under [No Dedicated fn/func Keyword](#no-dedicated-fnfunc-keyword).

## Introduction

### Motivation
Many languages need extra top-level keywords (`private`, `public`, etc.) to express access/authorization requirements for standalone functions. Khayyam believes such requirements can and do change over time, and that this is easily expressed through ordinary capsule methods rather than dedicated keywords — avoiding yet another category of special-cased, fixed syntax.

Separately, in nearly every mainstream language, the ability to chain method calls or pass one call's result directly into another is taken for granted. But this convenience also lets multiple distinct responsibilities silently accumulate inside a single function body or expression without any forcing function to notice. Khayyam treats the resulting verbosity as intentional: a method or widget that needs many named intermediate steps to do its job is very likely doing more than one job.

### Methodology

## Explanation

### Method Structure
A method (`mt`) is itself a type, structurally analogous to a capsule (`cp`) in that it is declared with `tp` and can be composed and referenced like any other type — but where a capsule is a unit that *holds* data, a method is a unit that *is* callable. By using the `mt` subtype, developers define an executable behavior and attach it to an owner. That owner is not limited to capsules (`cp`); a method can be attached to *any* type (`tp`), including an abstraction (`ab`) or even another method (`mt`) — wherever a receiver is genuinely warranted. 

The method signature follows this pattern:

```khayyam
tp {name} mt (self {owner_type}) ({influencing variables}...) ({influenced variables}...) { ___ }
```

#### Key Rules
- The owner group names the method's parent type. `tp Sum mt (self W32) (a W32, b W32) (total W32, err Error)`.
- **Runtime references and Capsule privacy**: The owner and each parameter name are paired with a Type in the signature. At execution, each position reaches an instance through a runtime reference, and the call passes that reference by reference; the reference identity is not the Variable Type identity. Capsule member privacy remains structural: a receiving method cannot directly access a Capsule member, and state changes only through behavior the Capsule exposes. (See [Influencing and Influenced Variables](#influencing-and-influenced-variables-not-inputs-and-outputs) for the call roles of the two parameter groups.)
- **Parenthesized Separation**: The owner, influencing parameters, and influenced parameters occupy three `()` groups, even when a group is empty. The groups distinguish the call roles of named Type contracts; they do not create different Type identities.
- **Call on the parent type**: `W32.Sum(a, b)(total, err)`. The name before the dot is the parent type in `self`. Inside the body, `self` is not invoked.
- **Owner parameter naming**: any name is grammar-valid; which one a project uses is that project's own rule.

Example:
```khayyam
tp Set mt (self Key) (value String) (err Error)
```

#### Method Invocation Rules
Khayyam strictly uses a single dot (`.`) operator for all method calls. The language intentionally rejects secondary tokens (such as `::`) to maintain syntax minimalism.

Every method names its parent type in the owner group. The call writes both groups. Two shapes:

```khayyam
tp Sum mt (self W32) (a W32, b W32) (total W32, err Error)
W32.Sum(a, b)(total, err)
```

`W32` before the dot is the parent type named by `self`. `(a, b)` influences. `(total, err)` is influenced. The body of `Sum` does not invoke `self`.

```khayyam
tp Set mt (self Key) (value String) (err Error)
k.Set(value)(err)
```

`k` is a variable of the parent type. The body of `Set` works on that instance.

When the parent type is itself a method, the receiver is that method, and the call still writes both groups.

#### Type-level arguments for `sc` and `mt`
A method call may supply a runtime reference to an instance of a declared Type, a code Scope, or a Method Type. A Variable Type is declared with the `vr` role; `vr` names that Type role and is not shorthand for a runtime instance. A code Scope may be received by a library method that drives it ([Khayyam → Scope](../khayyam.md#scope)); a Method Type may be supplied where the receiving contract accepts a Type-level argument. The signature and call contract determine what each position accepts.

Any argument position of a call, in either group, may receive a runtime reference or a Type-level argument; the grammar limits no position to `sc` or `mt`. Which form a position accepts is for the callee's signature to state, and what a compiler must support for both is [Compiler → An argument position may hold a variable or a type](../../compiler/compiler.md#an-argument-position-may-hold-a-variable-or-a-type).

A position of the influencing group may also hold a quoted form, whose shape [Khayyam → Keywords](../khayyam.md#keywords) states; what the callee receives is [Compiler → What a quoted form hands over](../../compiler/compiler.md#what-a-quoted-form-hands-over).

#### A method implements an abstraction by methods of its own
A method can implement an abstraction. It does so by defining methods whose owner is that method. Those methods are the method's own behavior: they state what it does internally. The method can present that implementation to tooling by composing an intent abstraction, as a capsule does with [`Type_Implementation_Intent`](../../type-implements/implements.md). Asynchrony is one such abstraction, decided at the method's definition; see [Agency → Definition-Site Over Call-Site](../agency/agency.md#definition-site-over-call-site).

#### Body-less Methods (FFI and Contracts)
A method is body-less when nothing follows its third group, so its line ends at the closing parenthesis of the influenced group. A line ending with `{}` instead carries a body, and an empty body is a body holding no command; the two are different declarations. This is legally used in two scenarios:

1. **Contract Definition**: Defining the required signature for an abstraction (`ab`). A conforming Type supplies the required implementation Methods, whether declared directly or inherited.
2. **Foreign Function Interface (FFI)**: When the receiver is a concrete capsule (`cp`), a body-less method states that the implementation comes from outside the language — a library, or a foreign object linked into the program.

### Influencing and Influenced Variables, Not Inputs and Outputs
"Input" and "output" are borrowed framings for the positions a method signature names. A method call may carry runtime references to instances, and an instance's Type may expose mutating methods; the parameter's call role therefore describes its relationship to this call, not an immutable property of its Type or instance.

Khayyam does not repeat this: instead of naming a method's variables by which end of the call they sit on (in vs. out), it names them by the *role they play in that specific call*:

- **Owner** (`self`) — the type instance the method is attached to and executes on behalf of. Most often a capsule, but not necessarily — see [Method Structure](#method-structure) for the full range of types a method can be attached to.
- **Influencing variable** — a variable that influences what the method does. This is what other languages call an "argument" or "input," but named for its actual role (it has *influence* — it affects the outcome) rather than for its position in a call.
- **Influenced variable** — a variable that is changed by the method as a side effect of the call. This is what other languages call a "return value" or "output," but named for its actual role — it is *impressionable* by this call — rather than for its position in the call.

These are relational call roles, not fixed properties of a Type. A runtime reference supplied in an influencing position in one call may be supplied in an influenced position in another; its Type identity does not change. The grammar's two parenthesized groups (`(influencing parameters...)`, `(influenced parameters...)`) declare which role each position has for that call.

#### The Open Question: One Runtime Reference in Both Call Groups
A genuine unresolved case is one runtime reference that plays both parameter roles in the same call. Consider `sk Socket` in a method that reads configuration values off `sk` (making it an influencing variable for that part of the method) and also calls `sk.Close()()` before returning (making it an influenced variable, since the socket's own internal closed-state has now changed as a side effect of this call). There is currently no settled contract for declaring or checking this dual role explicitly. The two groups describe influencing and influenced positions, but the runtime/reference model has not established whether one reference may occupy both positions or what aliasing and mutation guarantees follow. Atomic read-modify-write is not a counter-example: that case gets a dedicated method that owns the atomic operation as its own clear abstraction, so the call site never needs dual-role notation for it. No strong concrete example has yet been found where dual role survives as correct modeling; see the paired handoff's Open Questions.

### No Dedicated fn/func Keyword
In Khayyam, functions and methods are not separate concepts. There is no `fn`/`func` keyword in the grammar — but more importantly than the missing keyword itself, Khayyam treats the instinct to reach for a genuinely standalone, type-independent function as usually a sign of unfinished thinking about the behavior, not a real requirement of the behavior itself.

Consider `Sum(a, b)`, which looks like the cleanest possible example of a function needing no type identity at all. In practice it rarely stays that simple: what happens on overflow — does it saturate, wrap, or return an error? What if `a` and `b` are different numeric types — coerce, or reject? These aren't hypothetical edge cases; they are the actual behavioral questions an addition operation has, and they don't have one universal answer — they have an answer *per numeric type*. Once that's visible, `Sum`'s real identity stops being a mystery: it was never identity-less, it belongs to whichever type's arithmetic it is — `W32.Sum`, `I64.Sum`, `Decimal_64_64.Sum` — each with its own overflow policy and its own combination rules. The apparent standalone function was quietly borrowing behavior a type already owned; it just hadn't been asked to admit it yet.

This is the actual case for having no `fn`/`func` keyword: not "a capsule is the only allowed shape," but "a behavior that seems to need no owner almost always turns out to need one, once you look closely enough — usually the type of one of its own influencing or influenced variables." A "function" is, structurally, just a method (`mt`) attached to whichever type actually owns the behavior: `tp Sum mt (self W32) (a W32, b W32) (total W32, err Error)`, called as `W32.Sum(a, b)(total, err)`. A dedicated `fn`/`func` keyword plus access-modifier keywords was rejected as an unnecessary second category of declaration syntax on top of a model that already covers this case.

#### Example
Once in a while, a behavior really doesn't belong to any existing type — a one-off helper with no natural home. That is the case a small, purpose-built capsule with a `Do`-style method exists for:

```khayyam
// TimeHelper.When computes what a monotonic time will be, in nanoseconds, Duration d in the future.
tp When mt (self TimeHelper) (d NanoSecondDuration) (t MonotonicTime)

// use in this manner:
tp helper vr { TimeHelper }
tp t1 vr { MonotonicTime }
helper.When(d)(t1)
```

`When` names its parent type: `(self TimeHelper)`. The call is `helper.When(d)(t1)`.

A behavior is always expressed as a method, attached to whichever type owns it — `Sum` belongs to `W32`, so it is `tp Sum mt (self W32) (a W32, b W32) (total W32, err Error)`, called as `W32.Sum(a, b)(total, err)`. The wrapper-capsule-plus-`Do` form above is what is left when no existing type owns the behavior.

### Composition Depth as a Decomposition Signal (No Expression Chaining)
Khayyam method calls are statements, not chainable expressions (`a.Foo().Bar()` is not legal syntax). Every intermediate result requires an explicitly declared, named variable.

Because every method's influenced variables are written by reference into pre-declared variables (never returned as an expression value — see [Method Structure](#method-structure)), there is no syntactic slot in the grammar for one call's result to be fed directly as another call's input. A body that needs several steps therefore writes several declarations, each visible in the source where it happens. This applies uniformly, including to steps that feel like a single operation — a `parse → validate → transform → aggregate` pipeline has no syntactic shortcut that collapses its stages into one undifferentiated block. The verbosity of named intermediate steps is the price of that visibility, rather than a step count living only in a reader's head or a comment.
