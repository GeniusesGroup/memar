# Block
[Logical_Block_Address](/modules-plugable/computer/memory/block/protocol/logical-block-address.kh) is a zero-based coordinate interpreted within one selected [Memory_Block](/modules-plugable/computer/memory/block/protocol/block.kh). [Memory_Block_Geometry](/modules-plugable/computer/memory/block/protocol/memory-block-geometry.kh) reports provider block size and capacity. [Memory_Block_IO](/modules-plugable/computer/memory/block/protocol/memory-block-io.kh) owns read/write requests and their exact transfer contract.

A block size is positive; zero total capacity is a valid empty address space. Requests check ranges, byte-size multiplication, and provider representation before I/O. A zero-count request at an address from zero through capacity succeeds without I/O. Invalid range, arithmetic, representation, or source length returns [Error_Memory_Block_Invalid_Request](/modules-plugable/computer/memory/block/errors/invalid-request.kh). Read and Write report completed octets; buffer and provider failures remain visible through their concrete Error types.

This module defines logical LBA I/O, not physical NAND addressing, software Page framing, or Volume-to-LBA mapping. Stronger transfer atomicity, durability, replication, cache, or hardware-failure behavior is selected and declared by the provider/application composition; it is not a universal Block guarantee.

## Changelog
- 2026-12-11: A fresh independent review approved the LBA range, zero-count, Error, and Buffer partial-transfer contract.
