# NAND Page
[Nand_Page](/modules-plugable/computer/memory/page-nand/protocol/nand-page.kh) is one provider-bound physical NAND read/program unit. [Nand_Page_Geometry](/modules-plugable/computer/memory/page-nand/protocol/nand-page-geometry.kh) reports the positive size of its main data area; OOB/spare bytes are excluded. [Nand_Page_IO](/modules-plugable/computer/memory/page-nand/protocol/nand-page-io.kh) reads and programs that main data area, with buffer ownership and partial outcomes stated in its contract.

Programming requires exactly one Page's unread main-data octets; a mismatch returns [Error_Nand_Page_Invalid_Data_Length](/modules-plugable/computer/memory/page-nand/errors/invalid-data-length.kh) before I/O. Destination-buffer and provider failures return their concrete Error types and the completed-octet result identifies the confirmed prefix.

This capability does not claim a universal page size, OOB layout, ECC behavior, program count, bad-block policy, atomicity, replication, or persistence. A domain that needs OOB access or provider-specific NAND behavior selects an additional declared provider capability.

## Changelog
- 2026-12-11: A fresh independent review approved the physical Page, main-area/OOB, operation, and partial-error boundaries.
