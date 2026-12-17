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

This repository writes Khayyam source units, which contain Type declarations, in files named with the `.kh` extension. The extension is a repository naming convention; the language's inclusion address remains a URI and the toolchain's import-address rule does not require a path-shaped URI or a particular extension. See [File extension](#file-extension) and the [Import Address rule](../../../../../bundles/khayyam/rules/import-address/import-address.md#the-rule).

Project source location and resolution are separate from the Type relation expressed by a declaration. [Type Include](../../../../../modules/math/type-include/type-include.md) owns that source-level relation; [Modularity](../../../../../modules/knowledge/modularity/modularity.md#dependencies-between-modules-and-projects) owns Module identity and the repository's project dependency position. The project's resolver and the selected Khayyam toolchain apply their own source-discovery and acceptance policies, as detailed below and in Import Address.

The parser and Compiler contracts own detailed acceptance, diagnostics, and analysis of source after it is supplied. This document records the source distinctions that readers need in order to interpret the forms; it does not restate every lexical or tool-specific rule.

### Written lexical forms

The [toolchain scanner](../../../../../bundles/khayyam/core/src/scan.ts) currently distinguishes identifiers, quoted strings, punctuation, newlines and end of input. The declaration marker `tp` and selectors `in`, `vr`, `cp`, `mt`, `ab` and `sc` are recognized by spelling. The scanner accepts letters and underscore at the start of an identifier, and letters, decimal digits, underscore and hyphen in its continuation. It skips spaces, tabs, carriage returns and comments. A line comment begins with `//` and a block comment is delimited by `/*` and `*/`. A double-quoted string ends at the next double quote on the same line in this scanner.

These are the current scanner's observable rules. Its token categories and editor positions serve the toolchain. A Language.Lexical implementation would also need to identify the licensed Signs, preserve the original source extents and define how scanner faults map to unresolved spans or refusal. The scanner's JavaScript positions use UTF-16 code units. A consumer using another coordinate system needs an explicit mapping. The toolchain scanner alone does not provide that mapping or a Sign identity registry.

## Declaration forms

All declaration forms use the Type declaration marker and name a role or inclusion relation:

| Selector | Role or relation |
| --- | --- |
| `in` | Makes an existing Type available from a source URI; see [Type Include](../../../../../modules/math/type-include/type-include.md). |
| `vr` | Declares a Variable Type related to a parent Type; see [Type Variable](../../../../../modules/math/type-variable/type-variable.md). |
| `cp` | Declares a Capsule Type and its member references; see [Type Capsule](../../../../../modules/math/type-capsule/type-capsule.md). |
| `mt` | Declares a Method Type; see [Type Method](../../../../../modules/math/type-method/type-method.md). |
| `ab` | Declares an Abstraction Type and any composed requirements; see [Type Abstraction](../../../../../modules/math/type-abstraction/type-abstraction.md). |
| `sc` | Declares a Scope Type; see [Type Scope](../../../../../modules/math/type-scope/type-scope.md). |

The selector follows the Type declaration marker. Except for `in`, which expresses inclusion of an existing Type identity, each selector declares a Type role. The roles do not form one universal inheritance hierarchy; a declaration's Type identity and its relation to other Types remain distinct.

The table is the compact language index. Each section below explains the distinctions that are easy to misread and points to real declarations in the repository. [Quick syntax patterns](#quick-syntax-patterns) provides a direct writing reference.

### Type references and inclusion

A local Type reference names a Type visible to the source unit. An inclusion declaration associates a local name with a source URI that supplies an existing Type identity. Inclusion does not create a second Type identity and does not itself declare a package, Module, namespace, or runtime value.

The difference is between locating a declaration and naming its Type identity. The compiler or project resolver finds the source; the Type Include relation describes the source-level inclusion. Real included declarations appear throughout the repository, for example in [second.kh](../../../../../modules/time/duration/second.kh) and [type.kh](../../../../../modules/math/type/protocol/type.kh).

### Variable Type declarations

The `vr` form declares a Variable Type and names its parent Type. The relation is a Type declaration: the child retains its own identity while inheriting the parent contract as defined by [Type Variable](../../../../../modules/math/type-variable/type-variable.md). It is not a declaration of a runtime binding or an instance identifier.

The domain meaning of the Variable Type and the meaning of its parent relation belong to Type Variable. The language form does not decide how runtime instances or references are created. For concrete declarations, see [event.kh](../../../../../modules/process/event/event.kh), which separately declares its Variable Types and then refers to them from its Capsule.

A Variable Type that names an Abstraction as parent expresses a Type relation subject to the Abstraction contract. Structural satisfaction and behavioral substitution remain distinct from Type inheritance; see [Type Abstraction](../../../../../modules/math/type-abstraction/type-abstraction.md).

### Capsule declarations

The `cp` form declares a Capsule Type. A Capsule body refers to separately declared Variable Types as members; it does not create member Types or admit arbitrary Abstraction Types as if they were Variables. The owning [Type Capsule](../../../../../modules/math/type-capsule/type-capsule.md) document defines what membership means.

For a complete repository example, [event.kh](../../../../../modules/process/event/event.kh) declares the event's Variable Types before the Capsule that groups those member references. [second.kh](../../../../../modules/time/duration/second.kh) shows a Capsule declaration with no members. These declarations illustrate that the member references and Capsule Type have their own identities.

Membership alone does not specify access authorization, instance creation, storage, initialization, or runtime lifecycle. Those are separate contracts owned by their respective domains.

### Method declarations and calls

#### Declaration and call groups

The `mt` form declares a Method Type with three groups in order: owner, influencing, and influenced. Each group lists direct Type references separated by commas. The owner group names the owning Type. The other groups can be empty, and can reference any Type role. For example, `tp Resolve mt (Resolver) (Request_URI) (Resolved_URI, err)`. A call names its receiver and Method, then supplies the two call groups. Runtime bindings belong to the activation and are reached by their declared names.

#### Owner and behavior

A Method is callable through an explicit owner relation. The owner can be a Type other than a Capsule where that relation is declared, including an Abstraction or a Method Type when the declared relation permits it; Methods can also be required by an Abstraction. The source form does not create a runtime value or decide how a receiver name is initialized.

#### Repository declarations and calls

Use repository declarations as the concrete syntax examples: [Time_Point methods](../../../../../modules/time/time_point/protocol/time-point.kh) show body-less signatures, and its existing [English Details](../../../../../modules/time/time_point/protocol/time-point.eng.kh) is a legacy locale companion. New and deliberately revised Type Metadata use `<type>.metadata.kh` for language-independent definitions and `<type>.metadata.<language>.kh` for localized descriptions; [Sign](../../../../../modules/mind/language/sign/protocol/sign.kh) and its [shared Metadata](../../../../../modules/mind/language/sign/protocol/sign.metadata.kh) show the companion boundary. [Binary_Floating_Point](../../../../../modules/math/number/protocol/binary-floating-point.kh) shows Abstraction-owned Method Types. Calls through a Type name appear in [exact_parts.eng.kh](../../../../../modules/time/time_point/errors/exact_parts.eng.kh); calls through a value receiver appear in [nano-second.kh](../../../../../modules/time/duration/nano-second.kh).

#### One callable role and explicit steps

Khayyam has one callable declaration role, Method; it has no separate `fn` or `func` declaration selector. An explicit owner makes the behavior's Type relation visible, while a Method definition, a call occurrence, and an execution remain distinct. A call is not a chainable expression: an intermediate result must be named before a later call uses it. The examples linked above show calls as separate source operations. Making these steps visible is a syntax choice; it does not by itself mean a longer Method has more than one responsibility or should be split. This choice does not imply that every operation needs a new owner Type.

#### Body-bearing and body-less declarations

A Method may end after its two call groups or have a body. A body-less declaration can state a required signature or identify behavior supplied by an external realization; an empty body is still a body and is a different source form. The source form alone does not choose a foreign calling convention, linker behavior, target representation, or execution strategy.

#### Type-level arguments and quoted forms

Khayyam call positions may carry a Variable or a Type-level argument when the receiving Method contract admits that form. A Scope Type or Method Type can therefore be supplied to a Method that is designed to receive and use that Type-level argument. A position's acceptance of such an argument belongs to the receiving contract; the language form alone does not decide what the Method does with it.

A quoted form may appear in an influencing position. The Compiler contract explains what value is handed to the called Method and which guarantees apply; see [An argument position may hold a variable or a type](../../../../../modules/computer/compiler/compiler.md#an-argument-position-may-hold-a-variable-or-a-type) and [What a quoted form hands over](../../../../../modules/computer/compiler/compiler.md#what-a-quoted-form-hands-over). Quoting is a source form, not a general reflection or metaprogramming capability.

### Abstraction declarations

The `ab` form declares an Abstraction Type. Its required Methods are separate Method Type declarations associated with the Abstraction. A composition body, when present, names other Abstraction Types and includes their requirements; it is not an executable Method body. The repository's [Binary_Floating_Point contract](../../../../../modules/math/number/protocol/binary-floating-point.kh) is a concrete declaration example.

An Abstraction-owned Method uses direct Type references in its signature. Its influencing and influenced groups refuse a Capsule Type. A Variable Type reference identifies its definition and policies. Structural satisfaction relates independently identified Types and their Methods through the applicable signature contract.

Khayyam has no separate `implements` declaration form. Satisfaction is structural under the declared Method and Type relations. This allows a Type to meet a contract without an additional conformance declaration; the author may not have expressed deliberate intent. The optional intent relation is tooling input and does not change whether the required Methods exist; see [Type Implements](../../../../../modules/math/type-implements/implements.md).

Abstraction satisfaction is Khayyam's stated route for using different Types through a shared behavioral contract. Khayyam declarations do not introduce Type-parameter lists: when several signature positions require one Type identity, each position names that Type. Supplying a Type as a call argument is a separate relation and does not make the declaration generic. Khayyam also does not select an overloaded Method by argument Type or insert implicit Type conversions; a change of Type uses a named Method contract. A domain collection's element meaning and membership contract belong to its own Type.

An Abstraction does not provide a default Method body for the behavior its implementers are expected to supply. Those required Methods stay body-less in the behavioral contract, while executable behavior belongs to the Type that supplies it. A Type that wants to reuse behavior calls or delegates to its owner explicitly; the source form does not route a call through an implicit default. [nano-second.kh](../../../../../modules/time/duration/nano-second.kh) provides a concrete body-bearing example of one Method calling another. Compiler and target contracts own lookup and dispatch.

Type Metadata is a separate role. In this repository it lives in companion units named `<type>.metadata.kh` for definitions whose meaning is independent of human language and `<type>.metadata.<language>.kh` for localized descriptive Methods such as `Name`, `Summary`, and `Overview`. A body-bearing Method in either Metadata companion defines or presents information about that Type identity; it is not a required behavior of values that implement the Type's Abstraction and does not provide a default implementation for those values. Such Methods stay out of the primary protocol file and out of the Abstraction's composition block. See [Type Metadata Carrier](../../../../../modules/math/type/rules/type-metadata-carrier/type-metadata-carrier.md#the-rule) for the repository rule.

The [Binary_Floating_Point Abstraction](../../../../../modules/math/number/protocol/binary-floating-point.kh) and [R64 Capsule](../../../../../modules/math/number/primitive/r64.kh) illustrate distinct contract and realization identities. An Abstraction declaration names its own Type and can compose other Abstraction Types; Method signatures state the Type of each position directly.

### Scope declarations

The `sc` form declares a Scope Type. Scope is a semantic boundary, not simply a synonym for a source block; its meaning belongs to [Type Scope](../../../../../modules/math/type-scope/type-scope.md). Its language-level meaning is not intrinsically restricted to Method bodies. The surrounding declaration form determines how a Scope is expressed, while an organization may adopt a narrower placement policy without changing the shared concept.

## Domain operations

Khayyam's declaration forms do not give arithmetic its domain meaning. Mathematical operations are Methods owned by the Types whose contracts define them; for example, [Binary_Floating_Point](../../../../../modules/math/number/protocol/binary-floating-point.kh) declares behavior for that computational format while each realization keeps its own Type identity. A token or operation gains domain meaning from its owning contract, not from the fact that source can parse it.

## Metaprogramming boundary

Metaprogramming can mean distinct capabilities: wrapping behavior, transforming source or declarations, and inspecting declared or runtime structure. One capability does not imply the others.

The shared Type and Compiler contracts do not define a general decorator, macro-expansion, or reflection contract. The absence of such a shared contract is not a promise that every realization must prohibit every project-specific tool; it means no universal Khayyam capability is stated here. [Type Implementation Intent](../../../../../modules/math/type-implements/implements.md) gives tooling a declared intent to inspect for assistance; it is not a general reflection protocol and does not grant access to runtime state.

A future transformation or inspection capability needs a contract for what it can read or change and how the result remains reviewable. The language guide does not infer those capabilities from the existing Type roles.

### Closures and implicit state

As a modeling analogy, a closure that captures state resembles an implicit Capsule: captured values behave like unnamed member state, and the callable body behaves like behavior over that state. The analogy helps make the cost of hidden state visible; it does not make closures and Capsules semantically equivalent.

The shared Khayyam grammar has no dedicated `fn`, `func`, lambda, or closure declaration form and defines no universal closure-capture rule. A named Capsule with a Method can model a stateful callback when the receiving contract calls for that relation, but Khayyam does not require one Capsule per callback site. Passing a Method Type or Scope argument does not itself imply capture, Capsule construction, or a particular lifetime; those meanings belong to the receiving contract and the selected realization ([Type as Argument](../../../../../bundles/khayyam/rules/type-as-argument/type-as-argument.md), [Compiler](../../../../../modules/computer/compiler/compiler.md)).

Making callback state and behavior explicit can add naming and declaration work even for a one-use comparator. That is a real cost of the explicit model; whether a named Type is appropriate follows from the domain contract and the realization, rather than from a universal closure-to-Capsule conversion rule.

## Language and realization boundaries

Khayyam source forms express Type declarations and relations. They do not specify one universal runtime, allocation strategy, memory representation, scheduler, or target ABI. Those responsibilities belong to Compiler, Runtime, Memory/Reference, and the selected target.

The declaration forms embed no special `go`, `async`, or `await` form and choose no execution-agent representation. This keeps scheduling strategy outside the shared source model; it guarantees neither synchronous nor asynchronous behavior, suspension points, nor a particular scheduler. Those guarantees require contracts from the domains that own a Method's behavior and its execution ([Runtime](/modules/computer/software/execution-environment.md), [Concurrency](../../../../../modules/process/scheduler/scheduler.md#cpu-and-synchronization)).

This placement has two reasons. A keyword such as Go's `go` would commit programs to one execution-agent representation before the system model chooses its responsibilities and substrate. Caller-side `async`/`await` conventions can also make a method's suspension property propagate through callers and require conversion at call sites, the problem commonly called function coloring. Keeping these choices out of grammar leaves scheduling and agent models to the owning library, framework, or runtime. The grammar therefore does not define a method-level `Async` marker or determine whether a call blocks or suspends. The corresponding tradeoff is that static guarantees derived from an asynchronous compiler context, such as refusing blocking calls there, need an explicit contract from a library, runtime, rule, or tool.

Framework policies such as authorization, optional presence, defaults, naming conventions, and implementation intent are not extra Khayyam role selectors. Their owning domains define those policies and the checks that apply. A language declaration may provide structure for a policy without owning its meaning or enforcement.

A parser accepting or rejecting one form is evidence about that parser. A target accepting or lowering one program is evidence about that target. Neither, by itself, settles the shared Type model or a language rule beyond its declared contract.

### Project URI resolution and ecosystem boundary

The `in` declaration carries a URI for an existing Type. Khayyam defines the source-level inclusion relation, [Type Include](../../../../../modules/math/type-include/type-include.md) owns which Type is named, and [Modularity](../../../../../modules/knowledge/modularity/modularity.md#modularity-and-implementation-representation) owns Module identity and its distinction from physical representations. The project or toolchain resolves the URI to a source unit and applies its own discovery and acceptance policy. Those three questions remain separate: what source relation is written, what Module responsibility is represented, and how a particular project finds and accepts source.

#### Why the concerns stay separate

Programming languages and their surrounding ecosystems may couple three independently changing concerns: the language mechanism that refers to code, the logical Module that owns a responsibility, and the ecosystem mechanism that finds, versions, distributes, and verifies source. A repository move, package-management change, or distribution change can then force source-level or language-level change even when the responsible Module has not changed.

Khayyam separates those concerns. The language needs an explicit way to include a named entity from another source unit. It does not need to define repository identity, network transport, registry policy, dependency-version selection, or authentication. These are real needs, but they belong to the project, framework, and tooling layer, where they can evolve independently of the grammar.

The issue is not that package-oriented ecosystems fail to solve practical problems. It is that they commonly make one representation carry several meanings at once. The comparison below identifies coupling Khayyam avoids; it does not treat any ecosystem as generally inferior.

| Language / ecosystem | Concerns coupled to the programming model | Long-term consequence |
| --- | --- | --- |
| C / C++ | Physical file layout through `#include` | Logical inclusion depends directly on filesystem organization. |
| Java | Package hierarchy and directory structure | Namespace, storage layout, and module identity become tightly coupled. |
| C# / .NET | Namespaces, assemblies, and project structure | Several partially overlapping concepts determine a modular boundary through tooling conventions. |
| Go | Repository location, module identity, and dependency resolution | Import paths encode distribution details, so changes in hosting or dependency policy affect source code. |
| Rust | Cargo package model | The package manager strongly shapes the language's modular structure, making alternative module ecosystems harder to introduce. |
| JavaScript / Node.js | npm package resolution | Distribution conventions strongly influence module identity in the programming model. |

Programming-language grammar, package-management policy, repository hosting, and distribution mechanisms evolve at different rates. Combining them turns ordinary ecosystem evolution into pressure for language evolution. Khayyam's separation is intended to preserve a stable inclusion grammar while leaving its surrounding ecosystem replaceable.

#### Methodology

The decisions in this document are derived by modeling the concepts required for modular software construction independently of a programming language, operating system, file system, package manager, repository layout, or development tool. Existing languages and ecosystems are examined as possible implementations rather than authorities: the analysis asks which concepts they represent, which concerns they couple, and which implementation constraints shaped their architecture.

This methodology is shared with the broader conceptual work in [Modularity](../../../../../modules/knowledge/modularity/modularity.md). It remains material here because it governs how Khayyam-specific source constructs are evaluated. The language syntax is a consequence of the model — here, separation of source inclusion from distribution and resolution — rather than the starting point that determines the model.

#### Dependency selection and validation

A project or toolchain decides how a URI maps to a source unit. A project may use repository-relative paths or opaque identifiers if its resolver defines their meaning; neither spelling is more correct at the language level. For example, both `tp TcpConn in "modules/net/tcp"` and the form below are possible source spellings; a project resolver gives each URI its meaning:

```khayyam
tp URI in "modules-plugable/net/uri/protocol/uri.kh"
``` A URI spelling rule is therefore a resolver policy, not part of the Type Include relation. Version selection, source discovery, integrity verification, caching, distribution, authentication, and conflict resolution remain project or tooling responsibilities.

These policies may need to account for competing version requirements, offline cache behavior, and integrity failures. The language-level Type Include relation does not settle those policies and Khayyam does not claim a universal resolver algorithm. For this repository's actual Khayyam toolchain, the accepted URI and module-manifest base rules are stated in the [Import Address rule](../../../../../bundles/khayyam/rules/import-address/import-address.md#the-rule); project dependency ownership is stated in [Modularity](../../../../../modules/knowledge/modularity/modularity.md#dependencies-between-modules-and-projects).

#### Companion manifest proposal

A companion manifest was proposed as one possible location for project-level information needed to discover and consume a Module without inspecting its internal directory layout. It could map import roots to source locations, versions, or hashes while leaving the source relation unchanged. Depending on the project contract, that information may include Module identity, entry points, public contracts, dependencies, version constraints, integrity data, resolution rules, capabilities, compatibility, and human-facing metadata.

In that proposal, the manifest is not merely a dependency file: it is the formal external contract through which a Module can be identified, referenced, validated, and consumed without inspecting its internal directory layout. It describes the Module's published surface and the conditions under which external tooling resolves it. Dependency resolution is one responsibility derived from this contract, not the whole of it. Modularity continues to define a Module through its coherent responsibility, boundaries, and relationships. A change in manifest syntax, storage, or resolver does not change the Module's conceptual identity. A manifest can represent information needed to locate and validate a Module without replacing its identity.

The following content model is directional only; it is not a settled manifest schema:

```text
Manifest
│
├── Identity
├── Entry Points
├── Public Contracts
├── Dependencies
├── Version Constraints
├── Integrity
├── Resolution Rules
├── Capabilities
├── Compatibility
└── Metadata
```

Different build systems, package managers, deployment environments, and organizational infrastructures may interpret a project's manifest differently without changing Khayyam grammar. This separation would allow the language and its ecosystem to evolve independently while retaining a stable, inspectable module-facing contract.

A manifest could become an accidental second language if it absorbed concepts that belong in Khayyam's grammar, or if it were treated as the Module's definition instead of its external representation. Any eventual schema would need to preserve the boundary stated here.

The earlier tooling proposal considered two locations for version information:

1. **Embed it in the `in` address.** Rejected in that proposal because it would import a distribution and versioning concern into language syntax and make source code depend on external resolution conventions.
2. **Resolve it through a companion manifest.** Preferred in that proposal because it would keep the grammar stable while allowing framework tooling to evolve source-location, versioning, and integrity policies independently.

That preference records a design proposal, not the current default dependency mechanism of this repository. The current Memar project policy is owned by [Modularity](../../../../../modules/knowledge/modularity/modularity.md#dependencies-between-modules-and-projects), and the actual toolchain's URI interpretation is owned by Import Address.

#### File extension

This repository chooses `.kh` for files that have Khayyam language code. This naming convention does not require every `in` URI to end in `.kh`; the [Import Address rule](../../../../../bundles/khayyam/rules/import-address/import-address.md#the-rule) accepts URI forms without an extension or path separator when the resolver accounts for them.

#### Current boundary

The source form supplies a URI; the project resolver supplies its mapping and acceptance policy. Khayyam defines no universal URI scheme, manifest format, package model, version policy, or resolver implementation. The Type relation remains stable as projects and tools evolve those concerns.

## Quick syntax patterns

A declaration starts with `tp Name`, followed by a selector. The patterns below are schematic: capitalized words such as `Name`, `OwnerType`, and `URI` stand for source text to replace; `...` means repeat the preceding kind of item; square brackets mark an optional part. These metanotation marks are not Khayyam tokens.

```text
tp TypeName in "URI"
tp VariableType vr { ParentType }
tp CapsuleType cp {
    VariableType
    ...
}
tp MethodName mt (OwnerType) (InputType, ...) (OutputType, ...) [ { commands } ]
tp AbstractionName ab [ {
    AbstractionType
    ...
} ]
tp ScopeName sc {
    commands
}
```

- `in` takes a quoted URI. It includes an existing Type.
- `vr` writes its single parent inside braces on the same line.
- `cp` lists separately declared Variable Types, one per line; an empty Capsule may use `tp Empty cp {}`.
- `mt` always writes three parenthesized groups in order: owner, influencing parameters, influenced parameters. A parameter is `name Type`; write `()` for an empty group. The Method body is optional; if present, its opening brace follows the third group on that declaration line.
- `ab` may omit a composition block or list required Abstraction Types inside one, one per line.
- `sc` requires a brace-delimited body. Within a body, each command ends at a line break. A local Variable Type declaration has the form `tp LocalName vr { ParentType }`.
- A Method call has the form `receiver.Method(influencing arguments)(influenced variables)`. Both call groups are written, including when empty: `receiver.Method()()`. An influencing position may carry a Variable, quoted form, or Type-level argument when its receiving Method admits it; see [Type-level arguments and quoted forms](#type-level-arguments-and-quoted-forms).
- Method calls are not chainable expressions. Put each call on its own body line and name any intermediate value: `first.Do()(middle)` followed by `second.Use(middle)(result)`. The explicit sequence does not by itself mean that a longer Method has multiple responsibilities.
- These declaration forms define no tuple Type or tuple literal. When multiple values form an independently meaningful contract, give that concept a named Type; a temporary pair does not automatically need its own Capsule. See [Type and Modeling](../../../../../modules/math/type/type.md#type-and-modeling).
- Top-level declarations are separated by line breaks. A brace-delimited declaration body can span lines; each command inside an executable body is line-terminated.

For the role semantics and repository declarations, return to [Declaration forms](#declaration-forms).
