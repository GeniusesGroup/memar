# Scratch is the project's temp root
Status: Draft

## The rule
- **Agent scratch that is not a task content goes under the project's `temp/` root** (`scratch_root` in [`memar_location`](/bundles/memar/services/location/memar_location.py)), for example `temp/<task-id>/…`.
- **Never write scratch under `.agents/` itself** — not `.agents/tmp_*`, not a loose file beside `skills/` or `tasks/`. `.agents/` holds agent configuration and skill copies; it is not the scratch root.
- **A text that becomes a content is posted with the verb's text / standard input**, not staged as a file first, as [The scratch folder holds no content](/modules-plugable/knowledge/documentation/documentation/rules/temp-holds-no-content/temp-holds-no-content.md) states. When a `--content-file` is still required, that file path lies only under `temp/`.

## Why it exists
Owner correction (2026-11-13) on task `20261103-T100549Z-14796`: agents invented `.agents/tmp_changelog_….md` and similar paths. The one sentence in [`temp.py`](../../services/temp.py) already named `temp/`; agents still chose `.agents/` because durable task trees left the worktree and no absolute scratch path was printed. This rule names the forbidden place so the next chat does not invent it again.

## How a check would run
A chat that creates a file matching `.agents/tmp_*` (or any non-layout file directly under `.agents/` for scratch) breaks this rule. No automatic check runs today.
