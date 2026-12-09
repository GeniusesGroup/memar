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
- Modularity owns `Content_Module_Relation` and `Content_Requires_Module` recording/validation/listing. Cognition settles when a required-Module assignment is written through `Settle_Required_Modules_For_Content`.
- Decision_Making owns Yes/No pre-judgment over mechanically proposed Content candidates (`Judge_Context_Content_Candidates`). Mechanical ranking (including BM25) only proposes; it does not prove applicability or authorize access.
- Rule owns `Rule_Governs_Subject` exhaustive Rule-identity paging. Agency may compose that pager; it does not own applicability meaning or cognitive Yes/No.
- Agency does not own context. Optional join widgets that still sit under Agency (`Context_For_Content`, context indexes, answer/step bags) are transitional composition faces only: they merge identity-only answers from Mind, Rule, Text, Content, and Modularity. They do not choose required Modules, do not run Decision_Making, do not read bodies, and must not grow new context meaning under Agency. Relocation of those faces out of Agency follows Decision 180.
- A Rule and a Module may be two Type_Is facets of one Identifier. Any remaining Agency join widget is composition-only and must not replace Mind or Rule owners.

## Agent context

`Context_Compose` prepares task-start reading context. For each concrete work step, the agent separately requests relevant Rule Module identities; task startup does not prefetch a corpus of rules. Every stateless AI invocation receives its complete ordered Content-value bag, including relevant earlier user/model Content. Cache reuse can save byte-identical Stable-prefix transport but never supplies hidden model history.

Each component owner's retrieval returns Content identities to the selector. It does not return rule bodies or infer module membership from folders. Rule identity is established by Type_Is; Label remains owned by Label and Agency never infers it by enumerating Label titles.

## Cutover gates

- Complete the Module membership source and migration plan. The owner and relation/write contracts exist; physical store binding and classification of existing data remain open.
- Route every stored Text read through `Text.Read_Text`; Content only reports its component identities and types.
- Replace `attention_get_rules_for_subject`'s private-index/path/Label-catalog path with this composition order only: (1) Rule-owned identity paging (`Rules_Governing_Subject` / thin `Rule_Context_For_Subject`), (2) Cognition-settled `Content_Requires_Module` data via Modularity reads, (3) Decision_Making Yes/No over mechanical candidates (`Judge_Context_Content_Candidates`), (4) `Text.Read_Text` only for Yes results. Agency aggregates those owners in a widget; it does not own any of the four judgments. Do not cut over while treating BM25 order as the decision, and do not cut over until Graph/Type relation coverage is accepted.
- Evaluate relevant-context recall, irrelevant-context cost, cross-source duplicate suppression, and internal scan/output bounds before connecting selection to normal task startup.
- After cutover, remove old readers and context routes instead of keeping a compatibility fallback.

## Existing search commands

`task_ids` is an identity-listing service owned by Task; it narrows Task identities by Task facts and does not return plan/report text. Its `--words` does not search body text. `text_find` ranks file paths and Markdown sections, including task-record paths, rather than returning Content identities; it is not a valid context selector. Task-body retrieval must compose Text search, Content identity resolution, and Task/Timeline ownership, then return Task identities. Do not repair these ownership issues through help text alone.
