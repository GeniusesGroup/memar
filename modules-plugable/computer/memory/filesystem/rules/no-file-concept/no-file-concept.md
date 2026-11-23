---
Title: "No File Concept Outside the Filesystem"
Labels: Draft
Start Date: 2026-10-31
---
# No File Concept Outside the Filesystem
A rule of this repository, held for the [filesystem](../../filesystem.md). It applies wherever an abstraction, a service, a widget, an error or a document of a module other than the filesystem is written, in every language.

## The rule
- **Only the filesystem module declares filesystem-resource File, Directory or Path abstractions.** A directional adapter may import and name them solely as its declared lower contract; no upper domain or its consumers declare or use them. The URI module owns generic URI components such as `URI_Path`; Filesystem may use that component as a path relative to a Directory, but it is not a complete resource locator. `File_URI` is a complete URI identifier for one Filesystem location; it is distinct from `File_Identifier` and from Directory membership, and is optional. A File may carry multiple File_URI identifiers. The words `file`, `directory`, `folder`, `path` and their kin do not appear in another domain's abstraction, whatever they would mean there.
- **A domain keeps its own identity and meaning when an adapter maps it to a Filesystem resource.** That a subject is held as a file is the realization of the selected adapter, never part of the subject's contract.
- **A host-OS adapter realizes the Filesystem protocol over that operating system.** A module that needs a filesystem behavior missing from the protocol records the gap for the filesystem owner; a limitation of one realization belongs to that adapter.
- **A module imports the filesystem protocol only at an explicit adapter boundary.** The adapter names its direction (one upper protocol realized over Filesystem) and owns the conversion to `File_URI`, `URI_Path`, `Storage_File` or `Storage_Directory`; the upper protocol and its consumers do not import these concepts. This includes Store-over-Filesystem and Graph-over-Filesystem adapters. A module that merely needs to refer to a retained domain subject imports that subject's Identifier, and an adapter maps it to a MemoryAddress or File_URI only where its own lower contract requires.
- **Existing mentions are debts.** A module that names a file today is listed as a task to remove it; it does not receive new mentions while it waits.

## Why it exists
The owner's ruling (2026-10-31), at the review of the project module's abstraction, which named a folder, a top folder and a place as a path in a kernel module. A file is a storage artifact that leaked into the model ([Reevaluating the Filesystem](../../filesystem.md#storage-leakage-when-constraints-dictate-models)); naming it in a module's abstraction ties that module to the leak, and every later replacement of the files adapter would have to find and change each of them.

## Keep it or drop it
An organization whose system is bound to an operating system's files may name them in the module that uses them, and remain conformant to Memar's concepts, at the cost that each such module is re-written the day the files go.

## What this rule does not claim
- Filesystem resource semantics are evaluated per concern by the module's [Filesystem Need Check](../filesystem-need-check/filesystem-need-check.md); the check may conclude that filesystem use fits a concern.
- It does not forbid the word where it is the subject of text about the filesystem itself, such as a document that critiques it.
- It is enforced by no check this repository runs today; a reviewer asks of each name, "is this a file in disguise?".
