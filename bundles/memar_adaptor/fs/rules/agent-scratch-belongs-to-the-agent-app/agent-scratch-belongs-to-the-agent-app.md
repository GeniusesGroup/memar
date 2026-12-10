# Agent scratch belongs to the agent app
Status: Draft

## The rule
- **When an agent needs temporary filesystem storage, it uses its own agent app's scratch path** — outside Memar's repository and runtime paths. Memar is moving toward complete separation from the filesystem, so agent scratch does not live under Memar's paths.
- **Text that becomes a task content is posted directly through the verb's text or standard input**, without staging a file on disk first.
- **Prefer adding a tested service to Memar over writing throwaway scripts.** One-off scripts get rewritten repeatedly and carry no less risk of damage than other code; any script that is written is governed by [Tests First and Scoped](/modules/process/test/rules/tests-first-and-scoped/tests-first-and-scoped.md).

## Why it exists
Owner ruling (2026-12-10): agents dumped thousands of temporary files and untested scripts inside Memar's filesystem paths. Because filesystem concerns belong to `bundles/memar_adaptor/fs` rather than domain modules, this rule consolidates agent scratch guidance here and replaces the former negative/domain-misplaced rules (`temp-holds-no-content` and `scratch-is-project-temp`).
