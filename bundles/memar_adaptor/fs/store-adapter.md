---
Title: "Filesystem Memory Binding"
Labels: Draft
Start Date: 2026-11-01
ID: 498200
---
## Abstract
The [filesystem memory binding](./services/store_adapter/protocol/filesystem-memory-binding.kh) realizes the [Record](../../../modules-plugable/computer/memory/record/record.md) and [Graph](../../../modules/math/graph/graph.md) bindings over the host filesystem. Each opened capability owns its filesystem handle. The binding selects the memory root and parts format from project preferences.

## Persistence
Record parts with the same 16-byte identifier share one file. Its name is the canonical Identifier spelling, or the identifier's hexadecimal bytes when it has no spelling. The domain key selects a part within the file. The bound [Memory_Parts_Format](../../../modules-plugable/computer/memory/parts/formats/protocol/memory-parts-format.kh) packs and unpacks that map. The default is JSON and the format is configurable.

Core Graph and catalog addresses use the hexadecimal spelling of their complete address as the filename. Their values remain the bytes supplied by the owning domain. Existing compact Graph adjacency uses the original vertex file and relation parts. Per-edge values and layout revision guards use separate files named by their complete hexadecimal addresses. The legacy Graph binding opens that layout without converting it. Core Graph addresses occupy their own namespace and can coexist with legacy adjacency. Conversion between the layouts requires a separate migration.

A configured shard threshold selects an identifier-prefix directory for new node files. Existing flat node files remain in place. The root defaults to `.agents/memar/memory`; `filesystem-memory-root`, `filesystem-shard-threshold`, `filesystem-shard-prefix-length` and `memory-parts-format` select the binding parameters.

## Atomicity and recovery
The binding serializes access with the filesystem lock under `.files-store`. A snapshot captures the current generation and values. A commit checks the generation while holding the lock, writes a journal, replaces the affected files, advances the saved generation and removes the journal. An interrupted write is replayed under the same lock before a subsequent snapshot or commit. Invalid node bodies are checked before the journal is written.

The binding declares atomic batches, durability across process termination and sharing between processes. Replication and working-tree isolation are not declared. The filesystem module owns File and Directory; this binding owns their mapping to Record and Graph data.
