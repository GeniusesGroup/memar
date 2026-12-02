---
Title: "Khayyam Project Resolution"
Start Date: 2026-07-29
ID: 495930
---
# Khayyam Project Resolution

## Abstract
This document describes project and tooling concerns for locating Khayyam source. The architectural definition of a Module belongs to [Modularity](../../../knowledge/modularity/modularity.md); the source-level relation that names an included Type belongs to [Type Include](../../type-include/type-include.md). Dependency location, version selection, integrity, and caching remain framework or tooling responsibilities. A companion manifest is the proposed location for those concerns, but its format and resolution algorithm are not yet specified.

## Introduction

### Motivation
Programming languages often couple three independently changing concerns: the language mechanism that refers to code, the logical Module that owns a responsibility, and the ecosystem mechanism that finds, versions, distributes, and verifies source. A repository move, package-manager change, or distribution change can then force source-level or language-level change even though the responsible Module has not changed.

Khayyam separates those concerns. The language needs a small, explicit way to include a named entity from another file. It does not need to define repository identity, network transport, registry policy, dependency-version selection, or authentication. These are real needs, but they belong to the framework and tooling layer, where they can evolve independently of the grammar.

### Ecosystem Coupling
The issue is not that package-oriented ecosystems fail to solve practical problems. It is that they commonly make one representation carry several meanings at once. The comparison below identifies the coupling Khayyam avoids; it does not treat any ecosystem as generally inferior.

| Language / ecosystem | Concerns coupled to the programming model | Long-term consequence |
| --- | --- | --- |
| C / C++ | Physical file layout through `#include` | Logical inclusion depends directly on filesystem organization. |
| Java | Package hierarchy and directory structure | Namespace, storage layout, and module identity become tightly coupled. |
| C# / .NET | Namespaces, assemblies, and project structure | Several partially overlapping concepts determine a modular boundary through tooling conventions. |
| Go | Repository location, module identity, and dependency resolution | Import paths encode distribution details, so changes in hosting or dependency policy affect source code. |
| Rust | Cargo package model | The package manager strongly shapes the language's modular structure, making alternative module ecosystems harder to introduce. |
| JavaScript / Node.js | npm package resolution | Distribution conventions strongly influence module identity in the programming model. |

Programming-language grammar, package-management policy, repository hosting, and distribution mechanisms evolve at different rates. A design that combines them turns ordinary ecosystem evolution into pressure for language evolution. Khayyam's separation is intended to preserve a stable inclusion grammar while leaving its surrounding ecosystem replaceable.

### Relationship to Modularity
[Modularity](../../../knowledge/modularity/modularity.md) is the authoritative conceptual document for Module identity, responsibility, boundaries, relationships, optional Modules, and the distinction between modularity and its physical representations. This document does not redefine any of those concepts. It records only the consequence for Khayyam: file paths, directories, repositories, packages, manifests, and deployment artifacts may represent or help resolve a Module, but none is the language-level definition of one.

### Methodology
The decisions in this document are derived by first modeling the concepts required for modular software construction independently of a programming language, operating system, file system, package manager, repository layout, or development tool. Existing languages and ecosystems are then examined as implementations rather than authorities: the analysis asks which concepts they represent accurately, which concerns they couple unnecessarily, and which implementation constraints shaped their architecture.

This methodology is shared with the broader conceptual work in [Modularity](../../../knowledge/modularity/modularity.md), but it remains material here because it governs how Khayyam-specific language constructs are evaluated. The language syntax is a consequence of the model — in this case, the separation of source inclusion from distribution and resolution — rather than the starting point that determines the model.

## Explanation

### Module identity and inclusion

A Module is defined by its coherent responsibility and relations, not by a Khayyam declaration or a source directory. Khayyam's source-level relation for referring to a Type defined elsewhere is owned by [Type Include](../../type-include/type-include.md). This document covers project and tooling concerns that exist around that relation; those concerns do not change the identity of the included Type.

#### Inclusion Is Not Module Definition

The Type Include contract explains the distinction between referring to a Type and defining a Module: [Type Include](../../type-include/type-include.md#inclusion-is-not-module-definition).

### Naming Without Package Context

The source-name and local collision questions are owned by [Type Include](../../type-include/type-include.md#naming-without-package-context).

### When Two Included Names Collide

See [Type Include](../../type-include/type-include.md#when-two-included-names-collide) for the language-level distinction between source names and Type identity.

### Dependency Resolution and Companion Manifest

A project or toolchain decides how to locate the URI carried by a Type Include declaration. Khayyam does not fix a URI scheme or a universal resolver. A project may use repository-relative paths or opaque identifiers, provided its resolver defines how those URIs map to source.

Version selection, source discovery, integrity verification, caching, and conflict resolution belong to dependency management and tooling. A URI spelling rule is therefore a resolver policy, not part of the Type Include relation.

A companion manifest is a proposed framework/tooling location for mapping import roots to source locations, versions, or hashes while leaving the source relation unchanged:

```khayyam
tp TcpConn in "modules/net/tcp"
```

Because the manifest interprets the URI, another project may use an opaque identifier for the same kind of relation. Neither spelling is more correct at the language level; resolution makes the chosen spelling meaningful.

Until a manifest format and resolver exist, this document identifies the responsibility boundary without settling conflicting version requirements, offline cache policy, or integrity-failure handling.

### Manifest as the Module Contract
The manifest is not merely a dependency file. It is the formal external contract through which a Module can be identified, referenced, validated, and consumed without inspecting its internal directory layout. It describes the Module's published surface and the conditions under which external tooling resolves it. Dependency resolution is one responsibility derived from this contract, not the whole of it.

This does not make the manifest the ontological definition of Module: [Modularity](../../../knowledge/modularity/modularity.md) defines a Module through its coherent responsibility, boundaries, and relationships. The manifest is the framework-level representation of those aspects that consumers and tools need to discover and use. A change in manifest syntax, storage, or resolver must not change the Module's conceptual identity.

The following model is a directional content model, not yet a settled manifest schema:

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

Different build systems, package managers, deployment environments, and organizational infrastructures may interpret this contract differently without requiring any change to Khayyam grammar. This separation allows the language and its ecosystem to evolve independently while retaining a stable, inspectable module-facing contract.

The manifest can become an accidental second language if it absorbs concepts that ought to stay in Khayyam's grammar, or if it is treated as the Module's definition instead of as its external representation. Its eventual schema must preserve the boundary stated here.

Two locations for version information were considered:

1. **Embed it in the `in` address.** Rejected: it imports a distribution and versioning concern into language syntax and makes source code depend on external resolution conventions.
2. **Resolve it through a companion manifest.** Preferred: it keeps the grammar stable while allowing framework tooling to evolve its source-location, versioning, and integrity policies independently.
