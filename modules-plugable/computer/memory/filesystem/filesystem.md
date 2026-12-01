---
Title: "Reevaluating the Filesystem as a Fundamental Modeling Primitive"
Labels: Draft
Start Date: 2026-06-21
ID: "495004"
---
# Reevaluating the Filesystem as a Fundamental Modeling Primitive
This document deconstructs the default validity of File and Directory as primitives for modeling knowledge; the positive principles this critique motivates are stated in its companion, [Knowledge](../../../../modules/knowledge/knowledge.md).

## Abstract
This specification critically examines whether the traditional File and Directory abstractions should remain first-class primitives for modeling knowledge in modern systems. It argues that the filesystem is a "historical accident"—a stack of inherited assumptions where physical storage constraints leaked into mental and knowledge models. By analyzing how tools like Git function merely as repair mechanisms (patches) over the flaws of the file/directory paradigm, this document questions the foundational validity of filesystems for knowledge systems. It deliberately proposes no replacement for file-based knowledge modeling and does not define the filesystem resource contracts. Those declarations live beside their concepts: File and Metadata under their resource modules, content formats under `file-formats`, and operations under `services` (including root resolution under `services/resolve-root-directory`). The deconstruction serves a practical check: [Filesystem Need Check](./rules/filesystem-need-check/filesystem-need-check.md) evaluates whether a workflow needs filesystem semantics, concern by concern.

## Introduction

### Motivation
In developing knowledge management standards, organizations continuously default to file-centric tools (e.g., Git) and hierarchical storage paradigms. This forces multidimensional knowledge into rigid, single-parent hierarchical structures (directories) and isolated byte boundaries (files). The friction observed in tracking historical context, linking related concepts, and discovering information suggests that the underlying storage abstraction is fundamentally mismatched with knowledge modeling needs. We must ask: how many of our architectural layers are fundamental requirements, and how many are merely inherited assumptions?

### Methodology
This analysis deconstructs the historical assumptions of filesystems using graph theory and OS architecture. It analyzes the continuous need for workarounds to escape tree limitations (e.g., symlinks, tags) and reframes version control systems (like Git) not as independent innovations, but as direct patches over filesystem flaws. Unresolved questions from initial discussions are kept genuinely open in the paired handoff to drive future documents.

## Explanation

### Memar's Filesystem Protocol and Its Optional Use
Memar's filesystem resource contracts are declared beside the concepts they govern. File and URI are resource/value concepts; the generic Directory membership format belongs under `file-formats/directory`, with its byte encodings (JSON, compact binary, or backend-specific layouts) kept distinct. Root is itself a File subtype with a dedicated format under `file-formats/root`; its content identifies the namespace's root Directory by `File_Identifier`, while that Directory remains an independent File. Resolving the identifier into a Directory resource is a separate service under `services/resolve-root-directory`. Neither resource needs a URI. The contract is independent of POSIX, VFS, or any host operating system. A directional adapter may realize it over a lower contract when that contract supplies the required behavior; the adapter names that direction and owns the conversion at the boundary. The host-OS adapter is one realization, not the definition of the filesystem.

A Directory is a subtype of File and inherits its resource contract. File has no knowledge of Directory and may exist independently, without any membership or URI. A Directory's format-defined content records membership by child `File_Identifier`; one File may be a member of multiple Directories. A Directory does not own a child's name or URI. The namespace may therefore be a directed acyclic graph: a Directory can have multiple parents, but a membership that creates a cycle is refused. Lookup, membership mutation, content revisions, and change feeds are separate capabilities under `services`; none is required by the base File or Directory type. Cross-domain locking belongs to a shared process-level contract, not to Filesystem. Copy, move, and remove are higher-level workflows because Directory membership and URI Metadata are independent relations; they compose the relevant File and membership operations under an application policy. `File_Identifier` identifies the File resource. Each `File_URI` identifies a URI location; a File may have several distinct URI values, including in different namespaces, or none. Multiple URI values may resolve to one `File_Identifier`. Neither identity replaces the other, and Directory membership remains an independent relation.

The root-resolver service reads the root File's payload, which contains the root Directory's distinct `File_Identifier`, and returns that Directory resource without requiring a root URI; File identity belongs to File, not its fields; descendants are found by traversing memberships. `File_Metadata` is the filesystem view of a File's `Fields`; it exposes runtime Fields through `Observer_Fields` without defining a second field collection. The Field domain owns these collection views; see [Field → Two collection views](../../../../modules/computer/field/field.md#two-collection-views). Reusable filesystem field/value contracts live in separate folders under `filesystem/metadata/fields/`, independently of File core. `File_Name` is a Variable Type for the File's primary-name stem and stores only the name stem; it excludes the extension, which has its own distinct Variable Type, `File_Extension`. Whether the extension value may be absent and how a default is chosen are framework policies over that Type, checked by the applicable static analysis. An empty extension value can still represent an extensionless name; absence and an empty value are not the same state. When deriving the pair from a full name, only its final period after at least one preceding character separates the extension (`.env` has no extension; `archive.tar.gz` has stem `archive.tar` and extension `gz`). URI aliases may carry their own path suffixes. `File_URI` is a Variable Type that inherits URI's structure and methods while retaining its own Type_Identifier. `File_URIs` is a read-only view over runtime references associated with the declared `File_URI` Type. Multiple references may carry that same Type_Identifier while keeping distinct runtime reference identities; their values are not deduplicated by Type. These URI values may have path names different from `File_Name`; the filesystem contract imposes no conflict policy. `URI_Path` is a relative fragment, not a complete URI or a File identity.

File content and typed fields have separate revisions: `Get_File_Data_Snapshot` returns detached bytes with the content revision captured in the same read, while `Get_File_Content_Revision` reads the content revision alone. `File_Metadata_Revision` is a reserved Variable Type under `filesystem/metadata/fields/file-metadata-revision`; each reference/value mutation and its new revision form one coherent update. The one-action services under `filesystem/services/get-file-change-*` expose each File authority, its current sequence, and bounded ordered change pages across namespaces. Consumers that track several authorities use one watermark per source and request the changes after each cursor; a discontinuous or expired range prevents establishing continuous observation from the available history. This change history is independent of Directory membership and File content. Membership changes are atomic in the Directory File itself; locator values and their presence/default policies do not require a cross-resource atomic write or rewriting every descendant on a Directory move. Any locator propagation must be journaled, ordered and idempotent, and preserve unrelated runtime reference identities; its state belongs to the locator-propagation service rather than File's Fields. A partition table such as an MBR belongs to a lower device or volume layer, not to the filesystem namespace contract.

Filesystem remains an optional protocol layer. A domain uses it only when its work needs filesystem resource semantics; other workflows may choose a different protocol directly. The filesystem protocol does not interpret content, impose a layout on another domain, prescribe sharding, or assume a directory size limit. This document's critique of filesystem-shaped knowledge models remains relevant: having a filesystem protocol available does not make a file or directory the required model of every retained subject. The [Filesystem Need Check](./rules/filesystem-need-check/filesystem-need-check.md) evaluates that need one concern at a time, and the [Filesystem Decision Record](./rules/filesystem-decision-record/filesystem-decision-record.md) requires the resulting scope and rationale to be recorded.

### Filesystem as a Historical Accident
Nearly all modern software systems inherit an evolutionary stack of assumptions from the 1960s and 1970s computing era:
```
Block Device   -> File
File           -> Directory
Directory      -> Version Control
Version Control-> Knowledge Management
```
This stack was formed when memory was limited, disk storage was expensive, and random access required physical disk seeks. The filesystem was designed to manage **Persistence** and **Addressing**, not semantics. However, a "storage leakage" occurred: physical storage constraints dictated our mental models. Instead of a Knowledge Model dictating its Storage Projection, we allowed Block Device constraints to define how we structure thoughts (Directories).

### Storage Leakage: When Constraints Dictate Models
The most profound flaw of the filesystem is that it forces the limitations of physical storage into the conceptual domain.
```
Storage Concern  ->  Directory
Directory        ->  Mental Model
```
Because a physical block on a disk can only exist in one place at a time, a file can only have one parent directory. This physical singularity leaked into knowledge modeling, forcing complex, multi-faceted concepts into a single-parent hierarchy. A proper architecture must reverse this flow: the knowledge model must dictate the storage projection, not the other way around.

### File: An Artificial Knowledge Boundary
While directories are often criticized for their hierarchical limits, the File itself is an equally flawed primitive. Why is a "File" considered the atomic unit of knowledge?
A document, a Comment, an Image, a Task, and a Decision are semantically different but can all be "Content." By forcing them into Files, we create artificial byte-boundaries around knowledge. A file is merely a container for bytes, but knowledge is a continuous network of semantic relationships. Treating the file as the atomic unit shatters this network into isolated, unlinked fragments.

This points to a distinction that is easy to lose: a File is not Knowledge, it is a *representation* of knowledge frozen at a particular boundary. A document does not contain the knowledge that produced it—the reasoning, the rejected alternatives, the discussion that resolved an objection—it only contains the resulting artifact. Treating the file as if it *were* the knowledge (rather than one projection of it) is what makes the loss of surrounding context feel acceptable in the first place. A knowledge model should track this distinction explicitly, rather than conflating a document with the knowledge it represents.

### Directory as Tree: A Flawed Classification Model
The Directory is a strict classification system disguised as a storage mechanism. It forces a hierarchical, single-parent model (`belongs_to exactly_one_parent`) onto reality.
In graph theory, a directory tree is a highly restricted subset of a graph. Real-world concepts are multidimensional. A photograph represents Person, Event, Place, and Time simultaneously. A directory tree can only model one classification natively. The ecosystem has continually invented mechanisms to bypass this (Symlinks, Tags, Labels), which is an implicit admission that the tree model is structurally inadequate for multiple classification. The classification critique has empirical support: semantic filesystem research demonstrated that users of attribute-based systems found information 5-10x faster than hierarchical systems for real-world queries (Gifford et al., 1991).

### Path-Based Discovery vs. Semantic Discovery
The filesystem inherently assumes that discovery is based on location:
```
Location  ->  Discovery ("I know where it is")
```
This requires the human to maintain a mental map of the tree structure. However, almost all modern systems—search engines, semantic search, vector databases, and knowledge graphs—operate on a different paradigm:
```
Meaning   ->  Discovery ("I know what it is about")
```
None of these modern discovery mechanisms rely on paths. This does not mean path-based discovery is invalid in every case—a hierarchy like `Country -> City -> Street -> House` remains a legitimate and useful way to traverse certain relationships. The flaw is not that paths exist, but that the filesystem elevates *one* projection of relationships to the status of the *only* addressable one. A knowledge model should be able to expose path-like views (for humans who think that way) as one of several projections over a richer relationship graph, rather than forcing all discovery through location. Wikidata and the Google Knowledge Graph validate in practice that relationship-first models scale to millions of entities in ways tree-based models cannot.

### Git as a Filesystem Repair Mechanism
Tools like Git are often lauded as independent innovations. Architecturally, they are better understood as a layer of patches (repair mechanisms) over the flaws of the File/Directory paradigm:
*   **File** causes knowledge fragmentation and context loss. -> *Repaired by* **Commit Message** (an attempt to recover the lost context).
*   **Directory** creates concurrency conflicts when modifying shared trees. -> *Repaired by* **Branch** (an attempt to isolate changes). It should be noted that Branch is not solely a directory-escape mechanism—it also addresses the independent problem of concurrent development by multiple contributors. Its necessity is therefore only partially attributable to File/Directory flaws; the claim here is scoped to the concurrency-conflict dimension, not offered as Branch's complete justification.
*   **Directory** lacks semantic meaning. -> *Repaired by* **Tag** (an attempt to inject meaning).
*   **Filesystem** lacks history. -> *Repaired by* **Snapshot/Commit** (an attempt to freeze global state).

Git did not invent a new knowledge model; it built a sophisticated workaround layer to compensate for the fact that files and directories cannot natively represent context, concurrency, or history.

### Many Small Files Under a Malware Scanner
On a development machine whose operating system scans files as they are created, edited and read, the cost of keeping knowledge as many small files is real and paid by the scanner, not by the program that writes them. Measured on one Windows 11 machine with Microsoft Defender and no exclusions (task 20261020-T131910Z-22300, median of 5): creating and committing 200 small files cost the commands 0.42 s of CPU and Defender's engine 1.69 s; editing and committing them, 0.61 s and 2.01 s; a content check of a documents folder, 0.03 s and 1.20 s. The scanner's cost was about four times the work it watched, it ran on other cores so wall time (1.3 s for the 200 files) hid it, and reads cost as well as writes. Starting a process was small beside it (0.07 s for `git`, 0.18 s for `python`).

Excluding the whole working-tree folder from the scanner (an act of the machine's owner, undone by removing the exclusion) cut the scanner's cost to 0.52 s, 0.32 s and 0.22 s for the same three cases, a reduction of 69 % to 84 %, with wall time unchanged. Git's own settings did not reach this: `core.fsmonitor` halved `git status`, while `core.untrackedCache` and `feature.manyFiles` changed nothing measurable. Excluding the `git` and `python` processes was not needed once the folder was excluded, and it widens the exclusion to every file those processes open anywhere, so it is not recommended.

Two readings follow. The cost scales with the number of files written, so a system that stores its records as thousands of files pays it per record; moving the records into a few large files (the [memory port](../../../../modules/computer/memory/memory.md)) removes the cost, where a database file kept inside the same folder only moves it. And a developer who owns the machine and trusts the folder can remove most of the cost today by excluding the folder, at the price of that folder no longer being scanned.

### The Repository State (Snapshot) Fallacy
Git models history around "Snapshots" (the state of all files at a given commit). This assumes `Repository State` is the primary historical unit.
But a critical question arises: How often do we genuinely need to know the exact state of *all* files at a specific timestamp? 
For compiling code, it is necessary. For organizational knowledge, the answer is almost never. The business value lies in the *Task* or *Decision* that mandated the change. If repository-wide snapshots are rarely queried in knowledge systems, then half of Git's philosophical value collapses.

### Unikernel Criticism of Mandatory Filesystem Layers
The Unikernel architecture (e.g., MirageOS) demonstrates that a general-purpose filesystem is not a universal requirement. By compiling application files directly into a single OS image, Unikernels strip away the traditional Virtual File System (VFS) layer. 
It is important not to overstate this: this does not prove the filesystem is entirely unnecessary in all domains. It simply proves that the filesystem is *not universally required*. It transitions from an "inherent system necessity" to an "optional runtime capability," challenging the default assumption that all higher-level systems must rely on it. This optionality is borne out in practice: production adoption (e.g., Docker-based deployments, cloud-native applications) demonstrates that filesystem-less operation is viable for specific domains.

### Distinction Between Storage Engine and Content Model
Critiquing the filesystem does not mean abandoning storage. A base storage engine (typically Key/Value stores today) is still required for persistence. However, there is a strict architectural distinction between:
- **Storage Engine**: How bytes are persisted on physical media.
- **Content Model**: How knowledge is semantically structured, related, and queried.

The failure of the traditional filesystem is that it conflated these two concepts, forcing the content model to inherit the limitations of the storage engine.

### File/Directory as UI Projection, Not Domain Model
A refinement emerging from extended discussion: File and Directory may have always been primarily **user interface projections** — ways of interacting with stored information — rather than domain models reflecting the intrinsic structure of knowledge itself.

Consider: even systems that don't use files internally (chat applications, AI assistants, graph databases) often present file-like interfaces to users because people expect them. The filesystem metaphor persists not because it's conceptually correct but because it's familiar. This is consistent with the UI Projection ≠ Domain Model principle of the companion [Knowledge](../../../../modules/knowledge/knowledge.md) specification: the file explorer GUI is a valid projection, but treating that projection as the source of truth about knowledge structure is the error.
