# Method in Khayyam

## Abstract

This document describes the Khayyam source form for callable Methods: their owner and parameter groups, declarations with or without bodies, invocation syntax, and the language's choices about standalone functions and call chaining. The shared meaning of the Method Type role belongs to [Type Method](../../type-method/type-method.md).

## Introduction

### Motivation

Khayyam expresses behavior through named Method declarations with an explicit owner and named call positions. Its syntax does not add a separate `fn` or `func` form, and a call is not an expression that can be chained into another call. The sections below explain these language choices and show their source forms.

Access and authorization policy are separate concerns. This document does not assign authorization to a Method declaration or prescribe how a project grants access to a Type.

### Methodology

## Explanation

### Method Structure

A Method is a Type role for callable behavior; its shared meaning and identity are described in [Type Method](../../type-method/type-method.md). Khayyam writes a Method declaration with `tp`, its name, the `mt` role, an owner group, an influencing group, and an influenced group:

```khayyam
tp {name} mt (self {owner_type}) ({influencing variables}...) ({influenced variables}...) { ___ }
```

The owner need not be a Capsule. Khayyam allows a Method to name a Type as owner, including an Abstraction or another Method Type, where the declared relation and call make sense.

#### Key Rules

- The owner group names the Type to which the Method is attached. For example: `tp Sum mt (self W32) (a W32, b W32) (total W32, err Error)`.
- The owner, influencing positions, and influenced positions are written in three parenthesized groups, including when a group is empty. These groups give the positions their roles in this declaration and call; they do not create new Type identities.
- A Method's signature names Types for those positions. At a call, each variable position is passed by reference; that runtime reference identity is distinct from the Variable Type identity. This language-level passing contract does not choose a storage strategy or settle aliasing and mutation guarantees, which belong to the applicable Variable and memory contracts.
- Capsule state access is governed by the Capsule model. A Method signature does not grant direct access to a Capsule's internal members.
- The receiver parameter is written as `self` in the examples here. The language form names the owner Type in this position.

Example:

```khayyam
tp Set mt (self Key) (value String) (err Error)
```

#### Method Invocation Rules

A method call uses a single dot (`.`) between its receiver and Method name, followed by the two argument groups. The receiver may be written as the owner Type name or as a variable:

```khayyam
tp Sum mt (self W32) (a W32, b W32) (total W32, err Error)
W32.Sum(a, b)(total, err)
```

Here `W32` is the owner Type named by `self`; `(a, b)` fills the influencing group and `(total, err)` fills the influenced group. The Method body does not invoke `self` as a separate call.

```khayyam
tp Set mt (self Key) (value String) (err Error)
k.Set(value)(err)
```

Here `k` is a variable whose declared Type is the Method's owner. The call still writes both groups. A Method Type may itself be the receiver of a Method call; the same call form applies.

### Type-level arguments for `sc` and `mt`

The grammar permits a call position to carry a runtime reference or a Type-level argument. Whether a position accepts one form or the other is determined by the receiving contract. A Scope (`sc`) can be supplied to a library Method that drives it; a Method Type (`mt`) can be supplied where a Type-level argument is accepted. The compiler contract describes how a position may hold a variable or a Type ([Compiler: An argument position may hold a variable or a type](../../compiler/compiler.md#an-argument-position-may-hold-a-variable-or-a-type)).

A position in the influencing group may also use a quoted form. Its source form is described under [Khayyam Keywords](../khayyam.md#keywords), and the compiler contract describes what the quoted form hands over ([Compiler: What a quoted form hands over](../../compiler/compiler.md#what-a-quoted-form-hands-over)).

#### A method implements an abstraction by methods of its own

A Method Type may have Methods of its own, whose owner is that Method Type. Those Methods define behavior belonging to the Method Type. A Method may also compose an intent contract such as `Type_Implementation_Intent`; that protocol-level intent does not replace the ordinary satisfaction relation. Asynchrony is one such contract, selected at definition site ([Agency: Definition-Site Over Call-Site](../agency/agency.md#definition-site-over-call-site)).

#### Body-less Methods (FFI and Contracts)

A body-less Method declaration ends after its influenced group. A declaration followed by `{}` has a body whose command list is empty; those are different source forms.

An Abstraction may declare a body-less Method as a required signature. A concrete Capsule may also declare a body-less Method when its implementation is supplied outside the Khayyam body. The language form alone does not specify the foreign calling convention, linker behavior, or target artifact; those belong to the applicable target and compiler contracts.

### Influencing and Influenced Variables, Not Inputs and Outputs

Khayyam names the two call groups by the role their positions have in that call:

- **Owner** (`self`) names the Type to which the Method is attached.
- **Influencing variable** names a position whose value or referent can affect the call's behavior.
- **Influenced variable** names a position the call is permitted to affect or use for its result, according to the applicable call and runtime contracts.

These are call-relative roles, not permanent properties of a Type or variable. A Type does not become an “input Type” or “output Type” because it appears in one group. The two parenthesized groups are Khayyam's syntax for recording the positions' roles in the declaration and call. The exact mutation, aliasing, and reference-passing guarantees are not established by the spelling of those groups alone.

#### The Open Question: One Runtime Reference in Both Call Groups

The syntax writes influencing and influenced positions in separate groups, but the language and runtime contracts do not yet settle whether one runtime reference may occupy both groups in a single call, or what aliasing and mutation guarantees would follow. For example, a `Socket` reference might be read for configuration and also have its closed state changed by a `Close` call. Whether that counts as one reference in both roles, and how it should be declared or checked, remains open. Atomic read-modify-write does not settle this question: a dedicated Method can own that operation. No general rule is asserted here.

### No Dedicated fn/func Keyword

Khayyam has no separate `fn` or `func` declaration form: callable behavior is declared as a Method Type with an owner. This choice makes the owner and the behavior's Type context visible in the source.

For example, a sum operation may depend on the numeric Type's overflow policy and on which operand Types it accepts. A Method owned by the numeric Type can state that relationship directly:

```khayyam
tp Sum mt (self W32) (a W32, b W32) (total W32, err Error)
W32.Sum(a, b)(total, err)
```

A project may also give a helper behavior a dedicated Capsule owner when no existing Type is the intended owner:

#### Example

```khayyam
tp TimeHelper cp {}
tp When mt (self TimeHelper) (d NanoSecondDuration) (t MonotonicTime)

tp helper vr { TimeHelper }
tp t1 vr { MonotonicTime }
helper.When(d)(t1)
```

The Method names `TimeHelper` as its owner, and the call names the receiver. This body-less declaration uses the external-implementation form described under [Body-less Methods](#body-less-methods-ffi-and-contracts); the snippet illustrates ownership and call spelling, not how the target supplies that implementation. Khayyam does not create a separate function category.

### Composition Depth as a Decomposition Signal (No Expression Chaining)

A Method call is not a chainable expression in Khayyam. A form such as `a.Foo().Bar()` is not the call syntax; a sequence names its intermediate steps explicitly:

```khayyam
first.Do()(middle)
second.Use(middle)(result)
```

This keeps each call and intermediate name visible in the body. It also means that a sequence such as parse, validate, transform, and aggregate is written as separate calls rather than compressed into a chained expression. The language choice makes the sequence explicit; it does not by itself prove that a longer Method has multiple responsibilities.
