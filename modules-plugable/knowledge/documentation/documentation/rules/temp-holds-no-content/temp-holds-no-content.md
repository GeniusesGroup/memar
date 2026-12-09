# The scratch folder holds no content
Status: Draft

## The rule
- **A text that becomes a content of a task is not written to a file of `temp/` first,** because the MCP verbs take it directly. A task's `temp/` holds what has no content value, such as the output of a script.

## Why it exists
The owner's ruling, given in chat on 2026-11-01 while task 20261026-T200843Z-21460 was running, and recorded in the plan of task 20261101-T060801Z-24804. The reason below is the writer's inference, not the owner's: a text written to `temp/` and then posted from it leaves two copies of the same text.

## How the check runs
A file in a task's `temp/` whose body equals the body of a numbered content of the same task breaks the rule, and `memar content_check` reports it. Its scope is identical copies only: a text that differs, or was never posted, is not decided by it.

## Owed
Each item is owed by task 20261101-T060801Z-24804; the ids after `Owed:` are labels, not tasks.
- Done: `memar content_check` reports the file described above. Owed: task.temp-duplicate-check.
  - The writer's specification, to be confirmed by the owner: the body is the text after the front matter block, and a final newline is ignored.
- Done: the MCP property that carries a verb's standard input is named `text`, by the owner's ruling, on the verbs that read standard input only; a verb with a `text` argument of its own keeps it and has no such property. Owed: task.verb-text-parameter.

## Open points
Settled in part by owner correction 2026-11-13 on task `20261103-T100549Z-14796` and [Scratch is the project's temp root](/modules-plugable/management/task/rules/scratch-is-project-temp/scratch-is-project-temp.md):
- Agency's `context_compose` ending prefers the verb's text / standard input; `--content-file` only under the project's `temp/` scratch root, never `.agents/tmp_*`.
- `TEMP_SENTENCE` in [`temp.py`](/modules-plugable/management/task/services/temp.py) names script output without content value under the project's `temp/`; it no longer names a draft changelog (that case follows this rule: post with text, do not stage).
- Whether verbs drop their file options entirely remains open.

## What this rule does not claim
- It does not claim the open points are settled.
