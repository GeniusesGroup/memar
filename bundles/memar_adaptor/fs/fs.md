---
Title: "Memar Fs"
Labels: Draft
Start Date: 2026-11-02
---
# Memar Fs (a part of Memar Adaptor)
## Abstract
This part of [Memar Adaptor](../memar_adaptor.md) offers the acts on files and folders that an agent or a tool reaches for as verbs, each with the constraint that keeps a text or a path from being lost: make a directory link, list a tree, say whether a copy has fallen behind, and put a path in the recycle bin and never delete it. It is a bundle, where an outside system is met: the operating system's files are not a Memar concept outside the filesystem ([Filesystem Rule: No File Concept Outside the Filesystem](../../../modules-plugable/computer/memory/filesystem/rules/no-file-concept/no-file-concept.md)), and the bundle, which no module depends on, is where its words (file, folder, path, link, recycle bin) may appear. The abstraction is in [`services/`](./services/) and [`errors/`](./errors/); this document says what the bundle is, why, and what it costs. The code of the four acts lives in [`services/`](./services/), moved from the filesystem module, and its tests are in [`tests/`](./tests/).

## Adapter direction
This part is the home for host I/O behind the OS-neutral [Filesystem protocol](../../../modules-plugable/computer/memory/filesystem/filesystem.md). [`storage.py`](./services/storage.py) provides shared host-file operations and the bounded read cache. On Windows, cache hits are served by path from memory without file-stat calls; directory notifications invalidate changed paths, and callers that require a synchronous fresh read use `get_fresh_file_data`. When no invalidation watcher is available, reads bypass the cache. The current Python adapter still uses an internal cross-process lock; the generic keyed Lock protocol is awaiting its process-level owner placement decision. The filesystem Store adapter in [`services/store_adapter`](./services/store_adapter/) owns address-to-content persistence semantics and uses these operations; it does not open, stat, replace, or delete host paths itself. `File_URI` authority resolution remains a separate step. Store-over-Filesystem and Graph-over-Filesystem are distinct adapters owned with their upper contracts, and both use the same filesystem binding below them.

## Why a part of the adaptor
- **The verbs are the filesystem's leaf services, not its subject.** The filesystem module keeps its resource abstractions and protocols. This bundle owns host-I/O coordination, trash, checkout, and scratch-folder operations. The four verbs here are acts a caller performs through the Memar server, and a module states what its subject is and requires ([Kernel Neutrality](../../../modules/knowledge/modularity/rules/kernel-neutrality/kernel-neutrality.md#the-rule)). A bundle is a composition that may name any module and any outside system, and no module names a bundle ([Placement](../../../modules/knowledge/modularity/rules/placement/placement.md#the-rule)), so the dependence runs from the composition to its parts.
- **The explanation lives in the tool.** Every command verb (all but Copy) carries its constraint in its own help, and the listing of the command verbs reaches an agent with MCP as tools and an agent without it as a `commands` listing. No skill, project instruction or document needs to explain these acts in prose, or to name the path of a script.

## The verbs and what each refuses
The verbs, their parameters, their refusals and their errors are declared in [`services/`](./services/) and [`errors/`](./errors/). A failure that is not the caller's call to change is an error of its own, never a refusal.

A refusal changes nothing, except that Trash goes path by path and the paths before the refused one are already done.

## What it holds and what it leaves
It holds the four acts and the listing, and the services they stand on: the lock a daily job or a run takes (`fs_lock`), the adapters of the text domain's edit port to a real folder (`text_edit_store`, `text_edit_lock`) and the wiring of `memar text_edit` and `memar text_write` to the text domain's edit service (`text_edit_command`, reached from `modules/knowledge/text/services/text_edit` and `text_write`), the trash mechanism the verbs call (`fs_trash`), the shared storage API and read cache (`storage`), and the helpers they share (`_fs_common`). What a Memar repository is (`bundles/memar/services/location/repository.py`), the folders a copy never carries (`bundles/memar/services/machine/copy_excluded.py`), the target folder of a run and the lock of one install at a time (`bundles/memar/services/install/services/target.py` and `lock.py`) are of the Memar bundle, which asks them of the machine and not of this bundle. The filesystem module keeps only its Khayyam abstractions, documents, manifest and rules.

**Copy is a library service, not a command.** It has no command line and no help of its own; its only importer is the editor-extension code of [`bundles/memar`](../../memar/) (`bundles/memar/services/machine/editor_extension.py`) and no module imports it, and the command tree, the MCP tools and the `commands` listing carry the other five verbs.

## Words of the operating system, and a debt
The bundle names files, folders, paths, links and a recycle bin, which the [no-file-concept rule](../../../modules-plugable/computer/memory/filesystem/rules/no-file-concept/no-file-concept.md) lets only the filesystem name. The decision recorded here, for the owner to confirm: these verbs are the operating system's own interface, so the bundle names those things as the system's own words. This is the case the rule's "Keep it or drop it" allows, recorded as a debt under the rule's "Existing mentions are debts": each text of the bundle is rewritten the day the files go.

## Trade-offs
- **One face, not two.** The three command verbs and the two text verbs join the Memar server's single command tree and its MCP tools; a standalone entry point is a thin addition later.
