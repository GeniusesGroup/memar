---
Title: "Khayyam - Programming Language"
Start Date: 2025-04-24
ID: 484848
---
# Khayyam - Programming Language

## Abstract

Khayyam is a language for expressing named Type declarations and relations. It is a formal medium for expressing a model and the method by which its concepts relate, not merely a command stream for a machine. This document describes its source forms and language-level distinctions. A form's domain meaning belongs to the Type role it expresses; parsing and semantic analysis belong to Compiler; target representation and execution belong to the selected realization.

The language guide is an entry point: it gives the reader the declaration map, the important distinctions between forms, and links to concrete source declarations. The owning Type documents explain the concepts without defining Khayyam grammar.

## Documentation scope

Documents belong in this folder when they specify a Khayyam source form or a language-level relation among source forms. Concept definitions and unrelated domain contracts remain with their owning modules, including when Khayyam is their first realization. Compiler, linter, or runtime behavior may extend an implementation but does not redefine the domain concept. Documents are developed in place at whatever Status they carry, including Draft. The folder listing indexes these documents; this guide does not maintain a second list.

## Source units

A Khayyam source unit is written as a `.kh` file and contains Type declarations. Project source location and resolution are separate from the Type relation expressed by a declaration; see [Project Resolution](../compiler/project-resolution.md). A source URI used by an inclusion declaration locates an existing declaration according to the [Type Include](../type-include/type-include.md) contract.

The parser and Compiler contracts own detailed acceptance, diagnostics, and analysis. This document records the source distinctions that readers need in order to interpret the forms; it does not restate every lexical or tool-specific rule.

## Declaration forms

All declaration forms use the Type declaration marker and name a role or inclusion relation:

| Selector | Role or relation |
| --- | --- |
| `in` | Makes an existing Type available from a source URI; see [Type Include](../type-include/type-include.md). |
| `vr` | Declares a Variable Type related to a parent Type; see [Type Variable](../type-variable/type-variable.md). |
| `cp` | Declares a Capsule Type and its member references; see [Type Capsule](../type-capsule/type-capsule.md). |
| `mt` | Declares a Method Type; see [Type Method](../type-method/type-method.md). |
| `ab` | Declares an Abstraction Type and any composed requirements; see [Type Abstraction](../type-abstraction/type-abstraction.md). |
| `sc` | Declares a Scope Type; see [Type Scope](../type-scope/type-scope.md). |

The selector follows the Type declaration marker. Except for `in`, which expresses inclusion of an existing Type identity, each selector declares a Type role. The roles do not form one universal inheritance hierarchy; a declaration's Type identity and its relation to other Types remain distinct.

The table is the compact language index. Each section below explains the distinctions that are easy to misread and points to real declarations in the repository.

### Type references and inclusion

A local Type reference names a Type visible to the source unit. An inclusion declaration associates a local name with a source URI that supplies an existing Type identity. Inclusion does not create a second Type identity and does not itself declare a package, Module, namespace, or runtime value.

The difference is between locating a declaration and naming its Type identity. The compiler or project resolver finds the source; the Type Include relation describes the source-level inclusion. Real included declarations appear throughout the repository, for example in [second.kh](../../time/duration/second.kh) and [type.kh](../type/protocol/type.kh).

### Variable Type declarations

The `vr` form declares a Variable Type and names its parent Type. The relation is a Type declaration: the child retains its own identity while inheriting the parent contract as defined by [Type Variable](../type-variable/type-variable.md). It is not a declaration of a runtime binding or an instance identifier.

The domain meaning of the Variable Type and the meaning of its parent relation belong to Type Variable. The language form does not decide how runtime instances or references are created. For concrete declarations, see [event.kh](../../process/event/event.kh), which separately declares its Variable Types and then refers to them from its Capsule.

A Variable Type that names an Abstraction as parent expresses a Type relation subject to the Abstraction contract. Structural satisfaction and behavioral substitution remain distinct from Type inheritance; see [Type Abstraction](../type-abstraction/type-abstraction.md).

### Capsule declarations

The `cp` form declares a Capsule Type. A Capsule body refers to separately declared Variable Types as members; it does not create member Types or admit arbitrary Abstraction Types as if they were Variables. The owning [Type Capsule](../type-capsule/type-capsule.md) document defines what membership means.

For a complete repository example, [event.kh](../../process/event/event.kh) declares the event's Variable Types before the Capsule that groups those member references. [second.kh](../../time/duration/second.kh) shows a Capsule declaration with no members. These declarations illustrate that the member references and Capsule Type have their own identities.

Membership alone does not specify access authorization, instance creation, storage, initialization, or runtime lifecycle. Those are separate contracts owned by their respective domains.

### Method declarations and calls

#### Declaration and call groups

The `mt` form declares a Method Type with an owner group, an influencing group, and an influenced group, in that order. The owner names the Type to which the Method is attached. The identifier used for the receiver position is an ordinary parameter name; `self` is a convention in examples, not a required keyword. Each call group is part of the signature; either may contain no positions and is still written as a group. A call names its receiver, places the Method name after a single dot, and supplies the influencing and influenced groups in that order. The names influencing and influenced describe positions in this call, not permanent properties of their Types and not promises about allocation, mutation, aliasing, or storage. [Type Method](../type-method/type-method.md) defines the shared meaning of these positions and records which compatibility questions remain open.

#### Owner and behavior

A Method is callable through an explicit owner relation. The owner can be a Type other than a Capsule where that relation is declared, including an Abstraction or a Method Type when the declared relation permits it; Methods can also be required by an Abstraction. The source form does not create a runtime value or decide how a receiver name is initialized.

#### Repository declarations and calls

Use repository declarations as the concrete syntax examples: [Time_Point methods](../../time/time_point/protocol/time-point.kh) show body-less signatures, [their language details](../../time/time_point/protocol/time-point.eng.kh) show bodies, and [Float](../../math/protocol/float.kh) shows Abstraction-owned Method Types. Calls through a Type name appear in [exact_parts.eng.kh](../../time/time_point/errors/exact_parts.eng.kh); calls through a value receiver appear in [nano-second.kh](../../time/duration/nano-second.kh).

#### One callable role and explicit steps

Khayyam has one callable declaration role, Method; it has no separate `fn` or `func` declaration selector. An explicit owner makes the behavior's Type relation visible, while a Method definition, a call occurrence, and an execution remain distinct. A call is not a chainable expression: an intermediate result must be named before a later call uses it. The examples linked above show calls as separate source operations. Making these steps visible is a syntax choice; it does not by itself mean a longer Method has more than one responsibility or should be split. This choice does not imply that every operation needs a new owner Type.

#### Body-bearing and body-less declarations

A Method may end after its two call groups or have a body. A body-less declaration can state a required signature or identify behavior supplied by an external realization; an empty body is still a body and is a different source form. The source form alone does not choose a foreign calling convention, linker behavior, target representation, or execution strategy.

#### Type-level arguments and quoted forms

Khayyam call positions may carry a Variable or a Type-level argument when the receiving Method contract admits that form. A Scope Type or Method Type can therefore be supplied to a Method that is designed to receive and use that Type-level argument. A position's acceptance of such an argument belongs to the receiving contract; the language form alone does not decide what the Method does with it.

A quoted form may appear in an influencing position. The Compiler contract explains what value is handed to the called Method and which guarantees apply; see [An argument position may hold a variable or a type](../compiler/compiler.md#an-argument-position-may-hold-a-variable-or-a-type) and [What a quoted form hands over](../compiler/compiler.md#what-a-quoted-form-hands-over). Quoting is a source form, not a general reflection or metaprogramming capability.

### Abstraction declarations

The `ab` form declares an Abstraction Type. Its required Methods are separate Method Type declarations associated with the Abstraction. A composition body, when present, names other Abstraction Types and includes their requirements; it is not an executable Method body. The repository's [Float contract](../../math/protocol/float.kh) is a concrete declaration example.

An Abstraction-owned Method signature names Abstraction Types in its positions. This is a restriction on that Khayyam declaration form, not the general meaning of an Abstraction. A concrete Type may satisfy the contract while retaining its own identity; it does not become an instance of the Abstraction. The shared identity, composition, satisfaction, and behavioral-substitution concepts belong to [Type Abstraction](../type-abstraction/type-abstraction.md).

Khayyam has no separate `implements` declaration form. Satisfaction is structural under the declared Method and Type relations. This allows a Type to meet a contract without an additional conformance declaration; the author may not have expressed deliberate intent. The optional intent relation is tooling input and does not change whether the required Methods exist; see [Type Implements](../type-implements/implements.md).

Abstraction satisfaction is Khayyam's stated route for using different Types through a shared behavioral contract. Khayyam declarations do not introduce Type-parameter lists: when several signature positions require one Type identity, each position names that Type. Supplying a Type as a call argument is a separate relation and does not make the declaration generic. Khayyam also does not select an overloaded Method by argument Type or insert implicit Type conversions; a change of Type uses a named Method contract. A domain collection's element meaning and membership contract belong to its own Type.

An Abstraction does not provide a default Method body. Required behavior stays in the contract, while executable behavior belongs to the Type that supplies it. A Type that wants to reuse behavior calls or delegates to its owner explicitly; the source form does not route a call through an implicit default. [nano-second.kh](../../time/duration/nano-second.kh) provides a concrete body-bearing example of one Method calling another. Compiler and target contracts own lookup and dispatch.

The [Float Abstraction](../../math/protocol/float.kh) and [R64 Capsule](../../math/float/float-64.kh) illustrate distinct contract and realization identities. An Abstraction declaration names its own Type and can compose other Abstraction Types; Method signatures state the Type of each position directly.

### Scope declarations

The `sc` form declares a Scope Type. Scope is a semantic boundary, not simply a synonym for a source block; its meaning belongs to [Type Scope](../type-scope/type-scope.md). Its language-level meaning is not intrinsically restricted to Method bodies. The surrounding declaration form determines how a Scope is expressed, while an organization may adopt a narrower placement policy without changing the shared concept.

## Domain operations

Khayyam's declaration forms do not give arithmetic its domain meaning. Mathematical operations are Methods owned by the Types whose contracts define them; for example, [Float](../../math/protocol/float.kh) declares behavior for the mathematical concept while each realization keeps its own Type identity. A token or operation gains domain meaning from its owning contract, not from the fact that source can parse it.

## Metaprogramming boundary

Metaprogramming can mean distinct capabilities: wrapping behavior, transforming source or declarations, and inspecting declared or runtime structure. One capability does not imply the others.

The shared Type and Compiler contracts do not define a general decorator, macro-expansion, or reflection contract. The absence of such a shared contract is not a promise that every realization must prohibit every project-specific tool; it means no universal Khayyam capability is stated here. [Type Implementation Intent](../type-implements/implements.md) gives tooling a declared intent to inspect for assistance; it is not a general reflection protocol and does not grant access to runtime state.

A future transformation or inspection capability needs a contract for what it can read or change and how the result remains reviewable. The language guide does not infer those capabilities from the existing Type roles.

### Closures and implicit state

As a modeling analogy, a closure that captures state resembles an implicit Capsule: captured values behave like unnamed member state, and the callable body behaves like behavior over that state. The analogy helps make the cost of hidden state visible; it does not make closures and Capsules semantically equivalent.

The shared Khayyam grammar has no dedicated `fn`, `func`, lambda, or closure declaration form and defines no universal closure-capture rule. A named Capsule with a Method can model a stateful callback when the receiving contract calls for that relation, but Khayyam does not require one Capsule per callback site. Passing a Method Type or Scope argument does not itself imply capture, Capsule construction, or a particular lifetime; those meanings belong to the receiving contract and the selected realization ([Type as Argument](../../../bundles/khayyam/rules/type-as-argument/type-as-argument.md), [Compiler](../compiler/compiler.md)).

Making callback state and behavior explicit can add naming and declaration work even for a one-use comparator. That is a real cost of the explicit model; whether a named Type is appropriate follows from the domain contract and the realization, rather than from a universal closure-to-Capsule conversion rule.

## Language and realization boundaries

Khayyam source forms express Type declarations and relations. They do not specify one universal runtime, allocation strategy, memory representation, scheduler, or target ABI. Those responsibilities belong to Compiler, Runtime, Memory/Reference, and the selected target.

The declaration forms embed no special `go`, `async`, or `await` form and choose no execution-agent representation. This keeps scheduling strategy outside the shared source model; it guarantees neither synchronous nor asynchronous behavior, suspension points, nor a particular scheduler. Those guarantees require contracts from the domains that own a Method's behavior and its execution ([Runtime](../runtime/runtime.md), [Concurrency](../concurrency/concurrency.md)).

This placement has two reasons. A keyword such as Go's `go` would commit programs to one execution-agent representation before the system model chooses its responsibilities and substrate. Caller-side `async`/`await` conventions can also make a method's suspension property propagate through callers and require conversion at call sites, the problem commonly called function coloring. Keeping these choices out of grammar leaves scheduling and agent models to the owning library, framework, or runtime. The grammar therefore does not define a method-level `Async` marker or determine whether a call blocks or suspends. The corresponding tradeoff is that static guarantees derived from an asynchronous compiler context, such as refusing blocking calls there, need an explicit contract from a library, runtime, rule, or tool.

Framework policies such as authorization, optional presence, defaults, naming conventions, and implementation intent are not extra Khayyam role selectors. Their owning domains define those policies and the checks that apply. A language declaration may provide structure for a policy without owning its meaning or enforcement.

A parser accepting or rejecting one form is evidence about that parser. A target accepting or lowering one program is evidence about that target. Neither, by itself, settles the shared Type model or a language rule beyond its declared contract.
