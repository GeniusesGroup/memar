---
Title: "Memory View"
Labels: Draft
Start Date: 2026-10-23
ID: 497993
---
# Memory View

## Abstract
The active Memory View contract is a data-only presentation boundary. A domain-supplied `View_Presentation` receives one complete shared `Record` and returns a `View_Listing` of unique relative `URI_Path` and content entries. Application composition selects the presentation and the base against which those relative paths are interpreted. Memory View does not open or write filesystem resources. The filesystem refresh operation belongs to the Memar bundle and its filesystem adapter. Old project preferences, Record_Class registry, folder/guard, file/path, and builder-result declarations remain in the checkout as migration artifacts; they are not composed by the active presentation contract and still need a later runtime/consumer audit.

## Explanation

### Placement
The projection consumes the shared Record value and does not own Record storage, identifier, or adapter selection. A domain supplies its `View_Presentation`; application composition selects it for an invocation. The filesystem refresh command stays in the Memar bundle, which owns the interaction with the filesystem adapter. The old Memory View builder API and its project/folder preferences are retained only as migration artifacts; their runtime use has not been audited in this contract task.

### What the projection returns
- One `Record` is supplied to `View_Presentation.Show`; the presentation receives the shared `Record_Identifier` and complete non-empty `Record_Value`, not Store parts or tokens.
- A `View_Listing` preserves the sequence supplied by the presentation. Each `View_Entry` supplies a generic `URI_Path` relative to a base selected by composition and a complete content buffer. Paths are unique within one listing.
- The projection contains no root directory, filesystem resource, project preference, Store token, or persistence policy. Composition decides where and whether to materialize the returned content.
- Each `View_Entry.GetContent` call returns a fresh caller-owned buffer. The caller manages its `Deinit` lifecycle; neither the entry nor the presentation retains a reference to it.

### Tests and migration
The revised projection contract has not been implemented or tested here. Before implementation, add focused contract tests for passing one complete Record, unique relative URI_Path values, complete content buffers, caller ownership/Deinit, and no filesystem access in the projection. Existing View runtime and tests were not inspected in this contract-only phase and do not establish conformance to the revised contract.

## Changelog
- 2026-12-12: Replaced the Record-parts projection with the shared complete Record value; removed the main View abstraction's Project, folder and Build methods; made the active presentation output data-only relative URI_Path/content entries. Filesystem refresh and its service response remain with the Memar bundle. The old file-oriented declarations are retained as migration artifacts pending a scoped runtime/consumer audit.
