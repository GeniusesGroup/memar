---
Title: "Khayyam - Programming Language"
Start Date: 2025-04-24
ID: 484848
---
# Khayyam - Programming Language
Khayyam is a Type-centered language for declaring domain identities, their contracts, and callable behavior. Every declaration begins with `tp`; a declaration role determines whether the source defines a Type, includes an existing Type, or defines a scoped construct.

## Abstract
A Khayyam source names Types and relationships explicitly. A Type declaration has a stable identity; its instances and runtime references are separate. The language provides declaration forms for inclusion, Variable Types, Capsules, Methods, Abstractions, and Scopes. It keeps memory policy, allocation, scheduling, and framework governance outside its grammar.

## Introduction

### Motivation
Khayyam makes the domain model visible in source. A reader can see which Type a declaration names, which parent a Variable Type inherits, which methods a Type exposes, and which Abstractions a contract composes. Tools and frameworks may apply additional policies without changing these language-level identities or declaration forms.

### Methodology
This document is the language guide: it explains the source forms and their semantic roles, then points to the owning module for each detailed contract.

## Explanation

### File Extension
Khayyam source units use `.kh`. An inclusion names a source through a URI; how a project resolves that URI belongs to its modularity and tooling contracts ([Modularity in Khayyam](./modularity/modularity.md#dependency-resolution-and-companion-manifest)).

### Keywords
`tp` introduces every declaration. Its following role selects the declaration form. The language-level forms are:

#### Language Keyword in a Glance
| Source form | Role |
| --- | --- |
| `tp Name in "URI"` | Type inclusion |
| `tp Name vr { Parent }` | Variable Type |
| `tp Name cp { … }` | Capsule |
| `tp Name mt …` | Method |
| `tp Name ab { … }` | Abstraction |
| `tp Name sc { … }` | Scope |

### Declaration lines and names

Each declaration form is written on one line; a `vr` parent must be on that line. Braced bodies may span lines, and each command in a method body ends at its line break.

An identifier starts with a Unicode letter or `_`, followed by Unicode letters, decimal digits, or `_`; names are case-sensitive. A quoted form contains no quote or line break. It is used for an inclusion URI or in a call argument position; it is not a general string literal. [Method](./method/method.md#type-level-arguments-for-sc-and-mt) explains quoted call arguments, [Compiler](../compiler/compiler.md#what-a-quoted-form-hands-over) defines the value a quoted form hands to a call, and [Modularity](./modularity/modularity.md#dependency-resolution-and-companion-manifest) explains inclusion URIs.

### Type
A Type is the named domain contract defined by the [Type module](../type/type.md#definition-of-type). Khayyam’s `tp` forms make those identities and their relationships explicit. A local Type definition has its own `Type_Identifier`; importing it with `in` refers to that same identity rather than creating another. Human-facing names belong to the Type’s naming model ([Quiddity](../type/protocol/quiddity.kh)).

A Variable Type declaration gives a new Type identity and an explicit parent. It inherits the parent’s declared structure and callable methods; the parent keeps its identity and remains the source owner of inherited methods. Abstraction conformance is a separate relation: a Type that satisfies an Abstraction may be used where that Abstraction is required. Neither relation merges the identities involved. The language-specific judgments and method lookup contract are detailed in [Inheritance](./inheritance/inheritance.md) and [Polymorphism](./polymorphism/polymorphism.md).

#### Type Inclusion (`in`)
`in` includes one named Type from the URI written beside its name:

```khayyam
tp URI in "modules-plugable/net/uri/protocol/uri.kh"
tp File_URI vr { URI }
```

The included Type keeps the identity assigned by its defining declaration. The name before `in` is the name the source uses; Khayyam has no import alias form. Inclusion does not declare a runtime value, create a child Type, or imply that the addressed file is a module or package. The URI scheme and resolution process are defined by [Modularity in Khayyam](./modularity/modularity.md#inclusion-is-not-module-definition) and the consuming project’s resolver.

#### Variable Type (`vr`)
`vr` declares a Type whose role is a variable contract. It has its own Type identity and inherits its parent’s structure and callable methods:

```khayyam
tp File_URI vr { URI }
```

An instance of `File_URI` can call methods declared on its parent directly; the inherited method remains owned by its declaring Type and receives the child instance as `self`. A Variable Type declaration does not create an instance or runtime binding. Two declarations with the same parent remain distinct Type identities; importing one declaration in several places preserves that one identity.

A method body may declare a local Variable Type with the same one-line form. The declaration is a Type in the body’s lexical scope; it does not assert that an instance was constructed. Type identity, instance identity, and runtime binding/reference identity are separate concerns. The [Type Variable module](../type-variable/type-variable.md#overview) explains those identities and the module boundary.

#### Capsule
`cp` declares a Capsule Type. Its body lists the names of separately declared Variable Types:

```khayyam
tp W8 in "modules/math/integer/unsigned-8.kh"
tp Retry_Count vr { W8 }

tp RetryPolicy cp {
    Retry_Count
}
```

`W8` is a Capsule Type. `Retry_Count` is a separately declared Variable Type whose parent is `W8`; the Capsule body lists `Retry_Count`. A bare parent Type or Abstraction is not a Capsule body entry. Listing the Variable Type declares membership and does not create a runtime instance. Capsule members are private and are reached through methods on the Capsule. The complete member and privacy contract is in [Encapsulation in Khayyam](./encapsulation/encapsulation.md#capsule-structure-and-privacy).

#### Method
`mt` declares a callable Type and attaches it to the Type named in its `self` group. Its signature has three groups: the owner, influencing variables, and influenced variables. Each parameter name is paired with its Type:

```khayyam
tp Read mt (self User) (source URI) (result URI) { … }
```

A method call names its receiver and both call groups:

```khayyam
user.Read(source)(result)
```

The receiver may be a Type name or an instance reference, as allowed by the method contract. There is no separate `fn` declaration form; a Method is a Type role. Method bodies contain declarations, scopes, and calls; the detailed call, reference-passing, body, and body-less method contracts are in [Method in Khayyam](./method/method.md#method-structure). Capsule privacy and the absence of call-site `const` or `mut` modifiers are described in [Encapsulation](./encapsulation/encapsulation.md#capsule-structure-and-privacy).

##### Method Invocation Rules
The source form is `receiver.Method(influencing names)(influenced names)`. Both groups are present even when empty; calls use one dot. The target Type’s declaration determines the method and its behavior. Full invocation and lookup semantics are in [Method Invocation Rules](./method/method.md#method-invocation-rules).

#### Abstraction
`ab` declares a behavioral contract. Its required Methods are separate Type declarations attached to the Abstraction; its body may compose other Abstractions. An Abstraction contains no state or method implementation. A Type satisfies an Abstraction by meeting its declared method contract; satisfaction has no explicit implementation keyword. Only Abstractions may declare type parameters, for example `tp Assignment[T] ab`; parameters are available in their composition and method signatures. Capsules and Methods have no type-parameter form. The language has no type-inspection dispatch form; substitution and method resolution follow the declared Type contract. See [Abstraction in Khayyam](./abstraction/abstraction.md#defining-an-abstraction) and [Polymorphism](./polymorphism/polymorphism.md) for the supported relations.

#### Scope
`sc` declares a code Scope within a method body. A Scope is inert until a library-provided method drives it; Khayyam supplies no built-in branch, loop, or early-return syntax. A method body may also declare a local Type with `tp Name vr { Parent }`. That declaration has the method body's lexical scope and remains a Type declaration; it does not construct an instance or runtime binding. A Type included with `in` retains the identity of its defining declaration. Scope is a Type role; its general meaning is defined at [Scope — Type as Semantic Boundary](../type/type.md#scope--type-as-semantic-boundary). Library-defined control flow is covered by [Control Flow](../../process/control-flow/control-flow.md).

### Variable and runtime values
A Variable Type is a Type declaration; it is not an instance declaration. A Variable Type declaration does not construct an instance or bind a runtime name. Khayyam syntax does not define initialization, runtime instance identifiers, binding replacement, storage layout, allocation, reclamation, scheduling, assignment operators, inline value initializers, or a universal stack/heap/GC strategy. Khayyam defines no general literal grammar for domain data. Quoted forms are admitted only as inclusion URIs or call arguments; their call meaning follows the receiving Method and compiler contract. Those contracts belong to the applicable runtime and Memory/Reference domains. A runtime companion may describe a Type’s realization without adding runtime mechanics to its primary `.kh` declaration.

Khayyam has no universal `nil` or `null` token; absence is stated by a Type contract ([Memory](../memory/memory.md#absence-is-a-types-contract-not-a-universal-machine-condition)). Optional presence, default selection, authorization, and similar policies are not language keywords. Framework and analysis modules define their carriers and enforcement points over the relevant Type contracts.

### Domain-Driven Arithmetic
Khayyam has no built-in arithmetic or comparison operators. Domain operations are named Methods with explicit signatures and results; a Type or library owns the meaning and error behavior of each operation. The relevant value contracts live under [Math](../../math/math.md).

### Mechanism Summary
- `tp` introduces each declaration form.
- `in` makes an existing Type identity visible through a named URI reference.
- `vr` declares a new Variable Type identity that inherits an explicit parent.
- `cp`, `mt`, `ab`, and `sc` declare the other Type roles.
- Declarations describe Type identities and contracts; runtime construction and reference state are separate.
- Calls name the receiver and both parameter groups; arithmetic and control flow are library behavior rather than built-in operators or keywords.

### How Khayyam realizes Memory
Khayyam defines no universal memory strategy. The grammar does not prescribe allocation, reclamation, layout, pointers, or lifetime annotations. A runtime and its Types may provide different memory realizations under the language-independent requirements in [Memory](../memory/memory.md). Method and Capsule contracts determine what source code can call; memory-safety and teardown details belong to their owning domains.

### Khayyam Is Not Its Own Compiler or Runtime
The language specification defines source meaning. A compiler, linker, runtime, and host realize that meaning; their implementation choices do not become syntax unless the language explicitly defines them. Compiler-facing representations and checks belong to [Compiler](../compiler/compiler.md), and runtime execution contracts belong to [Runtime](../runtime/runtime.md).

### Separation of Syntax and Governance: A Principle
Khayyam syntax establishes which declarations, identities, and relationships a source may express. Framework governance may impose additional policies on those already declared Types and their instances. A governance policy does not create another language keyword or Type identity. The owning policy module states its enforcement boundary.

### The Grammar Refuses Protocol Semantics
The grammar expresses general forms such as Types, Methods, Abstractions, Capsules, and Scopes. Protocol-specific guarantees remain in the protocol that owns them; the grammar does not turn them into language keywords. Source inclusion and dependency boundaries are described in [Modularity](./modularity/modularity.md).

### Minimal Legislation: A Principle
The language specification states source forms and their meaning. Tool-specific conventions and framework policies belong to their respective systems; they do not add language syntax or alter a Type identity.

### Execution Semantics Philosophy
Khayyam aims to keep source-level behavior explicit and predictable while leaving execution mechanisms to the runtime contract. A source declaration states what a Type or Method means; the runtime selects how it is realized in its environment. This avoids making operating-system behavior an implicit language contract and permits one language model to be realized on different hosts without requiring a Khayyam-owned virtual machine.

### Behavior Over Type Identity
A concrete Type and an Abstraction remain distinct identities. Where a contract names an Abstraction, any conforming Type may satisfy that position under the language’s conformance rules. Where a contract names a concrete Type, substitution follows the explicit inheritance relation and the applicable contract. See [Type](../type/type.md#categories-of-type) and [Polymorphism](./polymorphism/polymorphism.md).

### Type Principles Realized
Khayyam realizes the Type model through five roles: Variable Type, Capsule, Method, Abstraction, and Scope. Khayyam declares no built-in primitive domain Types or general scalar literal form; domain values are named through Type declarations, while concrete representation belongs to each Type's realization. A quoted form is limited to an inclusion URI or a call argument and is not a general string literal. These boundaries do not require every Type to use a Capsule realization. The roles and their relations are defined by [Type](../type/type.md#categories-of-type). Encapsulation, method structure, Abstraction conformance, and Type inheritance are detailed in their respective Khayyam modules.

### System-Modeling Language Philosophy
Khayyam is intended to express a system’s named concepts and the relations among them, rather than provide a large collection of implicit runtime conveniences. The Type model and its owning domains carry that architectural context; this document focuses on the language forms used to express them.

#### Long-Term Architectural Potential
Khayyam favors architectural longevity over short-term feature completeness, accepting more upfront modeling effort when it makes a long-lived system clearer; this can be costly for a short-lived prototype. Organization-specific policy, a host’s execution mechanism, and one protocol’s vocabulary remain outside the grammar unless they define such a general relationship.

### Self-Documenting Code and Naming
A declaration’s Type name identifies the concept it declares. A Method’s name and signature state its operation and contract; language-specific naming conventions and Type human-facing metadata are owned by the [Type naming model](../type/protocol/quiddity.kh) and the organization’s rules. The grammar does not turn comments or prose into declaration identity.

### Syntactic Atomicity and Semantic Clarity
Each source form should communicate one semantic role. Clear boundaries reduce overloaded meanings and context-dependent interpretation, making source easier for people and tools to understand, validate, transform, and maintain. This is a design aim whose practical benefit should be assessed through use, not assumed from the principle alone.

### Domain Modeling Principles
A Type earns its identity from the domain contract it names, not merely from a convenient syntax keyword. The general modeling method is owned by [Modeling](../../knowledge/modeling/modeling.md); Khayyam supplies the source forms that express the resulting Types and relationships.

#### Resistance to Primitive Obsession
Domain meaning is expressed through named Types rather than anonymous primitive literals. Concrete representations and encodings belong to the Type’s realization and its Codec, not to the declaration keyword.

#### Resistance to Utility-Oriented Architecture
Methods are attached to the Types whose contracts own their behavior. How a project organizes shared behavior and names its modules is governed by its domain model and tooling rules.

### Naming
Khayyam is named after Omar Khayyam, the Persian mathematician, astronomer, philosopher, and poet. The language’s design is defined by its Type model and source contracts, not by the name’s history.
