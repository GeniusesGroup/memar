---
Title: "Content Context Retrieval"
Labels: Draft
Start Date: 2026-11-28
---
# Content Context Retrieval

The normative contracts live in Khayyam. This note records the decisions that gate their runtime cutover.

## Ownership

- Task and Timeline supply the Content identities placed on a task's timeline.
- Content identifies its component identities and types. It does not duplicate component bodies.
- Text owns stored Text values. `Text.Read_Text` is the single owner read for a Text identity; every other reader composes that response instead of rebuilding text retrieval.
- Modularity owns the `Content_Module_Relation`, its reads, and writes.
- Agency's optional `Context_For_Content` consumes source and already-selected Content identities, discovers optional `List_Content_By_Query_Component` services from each component owner's Module, merges their identity-only retrieval results, deduplicates candidates, and returns bounded additional Content identities. Each owner reads its own query component; Agency does not contain a modality switch, append all Module members, or read component bodies.
- A Rule and a Module are two simultaneous Type_Is facets of one Identifier. `List_Rule_Modules_For_Subject` returns Module identities filtered by the Rule facet. `Rule_Context_For_Subject` is the agent-facing Agency widget that expands Rule Module members, applies shared context selection, and reads Text only through Text.Read_Text.

## Agent context

`Context_Compose` prepares task-start reading context. For each concrete work step, the agent separately requests relevant Rule Module identities; task startup does not prefetch a corpus of rules. Every stateless AI invocation receives its complete ordered Content-value bag, including relevant earlier user/model Content. Cache reuse can save byte-identical Stable-prefix transport but never supplies hidden model history.

Each component owner's retrieval returns Content identities to the selector. It does not return rule bodies or infer module membership from folders. Rule identity is established by Type_Is; Label remains owned by Label and Agency never infers it by enumerating Label titles.

## Cutover gates

- Complete the Module membership source and migration plan. The owner and relation/write contracts exist; physical store binding and classification of existing data remain open.
- Route every stored Text read through `Text.Read_Text`; Content only reports its component identities and types.
- Replace `agency_get_rules_for_subject`'s private-index/path/Label-catalog path with `Rule_Context_For_Subject`, backed by `List_Rule_Modules_For_Subject` and `Context_For_Content`.
- Evaluate relevant-context recall, irrelevant-context cost, cross-source duplicate suppression, and internal scan/output bounds before connecting selection to normal task startup.
- After cutover, remove old readers and context routes instead of keeping a compatibility fallback.

## Existing search commands

`task_ids` is an identity-listing service owned by Task; it narrows Task identities by Task facts and does not return plan/report text. Its `--words` does not search body text. `text_find` ranks file paths and Markdown sections, including task-record paths, rather than returning Content identities; it is not a valid context selector. Task-body retrieval must compose Text search, Content identity resolution, and Task/Timeline ownership, then return Task identities. Do not repair these ownership issues through help text alone.
