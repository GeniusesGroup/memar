---
Title: "Filesystem Decision Record"
Labels: Draft
Start Date: 2026-11-23
---
# Filesystem Decision Record
A rule of this repository, held for [the filesystem](../../filesystem.md). It applies after a filesystem need check reaches a conclusion.
## The rule
- **Record the filesystem choice explicitly for each checked concern, with the reasons that support it.** State whether the concern uses a full filesystem dependency, a filesystem projection at an external boundary, or no filesystem layer.
- **Name the concern and the relevant need-check findings in the record.** A choice inherited from an earlier design receives the same explicit examination as a new choice.
- **Keep the recorded scope local to the concern.** A decision for one concern does not settle filesystem use for the system's other concerns.
## Why it exists
An unexamined substrate choice becomes an architectural premise without showing which need justified it. A durable record makes the scope, reasons and consequences reviewable when the design changes.
## What this rule does not claim
- It does not decide which of the three outcomes a concern should take; the [Filesystem Need Check](../filesystem-need-check/filesystem-need-check.md) supplies the criteria.
- It does not prescribe the project's record format or replace the project's decision process.
