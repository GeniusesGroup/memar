---
Title: "Normative References"
Start Date: 2026-10-16
ID: "497823"
---
# Normative References
This is the rule for Agency's curated index of sections that may govern each kind of work, listed in this folder one list per kind beside one list every kind considers during per-step context selection. It is a rule of Memar's scripts, whose `agency` domain declares the kinds of work ([`acts.py`](../../../../../modules-plugable/management/task/labels/acts.py); `memar attention_get_act_context --help` names them), and it lives in the scripts' `rules/` folder as [Where Rules Live](../../../../../modules/process/rule/rule.md#where-rules-live-rules-beside-protocol) says; it moves to the `rules/` folder of the scripts' `task` module when the scripts become modules (task 20261015-T123046Z-17544), since its subject is the kinds that module declares ([Which Module a Rule Belongs To](../../../../../modules/process/rule/rule.md#which-module-a-rule-belongs-to)). The lists and this rule stay with Content; the composer that prints them is an Attention widget (`modules-plugable/mind/attention/widgets/context_index/`).

## The rule
The lists are the Agency's curated index of sections that may govern an act. They retain the owner's obligation set and the reason each section is relevant; they do not require an agent to load every listed body at task startup. For each step, Agency selects context by the step's subject, and the agent reads the governing sections that apply before acting. A full-list print is for an explicit audit or comparison that needs the whole index, not the default handoff to every agent.

The normative claim is stated here; no other Memar document states it. The Memar skill instructs the agent to find and read the governing sections for each step's subject ([Fetch before each step](../../../../../.agents/skills/memar/SKILL.md#fetch-before-each-step)), and that instruction is the agent's runtime form of this claim, not a second owner of it ([Normative Claim and Executable Form](../../../../../modules/process/rule/rule.md#normative-claim-and-executable-form) lets the claim move with the Rule while the other place links back).

## Why it exists
What an act reads is one owner's selection across many documents, and a selection of that kind has no natural home in any of the documents it selects from. Kept apart, in a folder of its own, it is reviewed whole, it can be kept or dropped per project, and each entry carries the hash of its section as it read when the entry was last reviewed, so a section whose meaning moved under its entry is found by a check instead of going stale silently. Before this rule the selection was written in the code that composes an act's context, where nothing could tell when a passage it named had changed.

## Normative and informative
*Normative* and *informative* are taken in their established sense in standardization, not narrowed: in the ISO/IEC Directives, Part 2 (its clause "Normative references") and in the IETF's RFCs alike, a normative reference is a cited document, or part of one, indispensable for applying the citing document, and an informative reference helps understanding and binds nothing. The lists here are a normative index for an act: they identify curated governing sections and why each may matter. Subject search selects the applicable section for a step; a search result is a discovery aid, and the section itself remains the authority.

## A list and its entries
A list is a file `normative_references-<word>.md` in a declared place, `<word>` being a kind's word or `every_act`. It holds a level-1 title, one sentence on why its act reads these sections, and its entries; it has no front matter a program reads.

An entry is one line at column 0, outside a fenced block: a list item whose text begins with a link to the section, then ` — ` and one sentence saying why the act reads it, then, last on the line, the review mark — a code span holding `reviewed` and the hash `memar content_get_section FILE '#anchor' --hash` prints for that section. For illustration:

```
- [Modeling Rule → Modeling Workflow](../../../../mind/modeling/rules/modeling-workflow/modeling-workflow.md) — a design ends in a module's contract, and its eighth step is the gate. `reviewed c8900bbbb4cb`
```

- **The link** is relative, to a Markdown file of the place's repository, with an anchor for a section or none for a whole document; in a project's list it may instead be a passage of Memar named by Memar's published URL, which is read and hashed from Memar's checkout. It is never root-relative (`/docs/...`), which in a project's list could mean the project's root or Memar's.
- **The why** is the entry's comment: a reason kept beside the fact it explains, not a second statement of the fact.
- **The mark** says the section was reviewed for this act as it reads now. A section that changes since has to be read again and its entry's mark updated; a section that was split gets an entry for each part the act must read.
- **A drop** — an entry in a project's list beginning `- Not read here: ` before its link — removes one of Memar's passages from that project's acts; its why is its reason, and it carries no mark.
- Any other text of a list, a link in its sentence included, is not an entry: the shape is the declaration.

The entries are the one statement of the curated index for an act, and no document restates them. The why sentences carry the selection's judgment about why a section may matter, so a list is not a derivative inventory ([No Fabricated or Redundant Provenance](../../../../../modules-plugable/knowledge/documentation/documentation/documentation.md#content-rule-no-fabricated-or-redundant-provenance)).

## Declared places
A list is read only where lists are declared to live, so that a fixture or an illustrative example saved under a list's name binds nobody.

- **In Memar**, this folder, a constant in the code that reads it. It is not a preference, because Memar's lists bind every project and are found the same way from every one.
- **In a project**, the folders the `normative_references` key of the `memar:` block in the project's `manifest.yaml` names: one or more paths relative to the project's top folder, separated by commas, each a folder inside the project and none the top folder itself. Only the lists directly in each folder are read, not below it; a named folder that does not exist is reported, not read as an empty list. Empty or absent, the project has no lists of its own and its tasks read Memar's alone.
- **Anywhere else**, a file named like a list is never read, and `memar content_check` warns of it.

## Enforcement
- **Full-list audit**: Agency's `memar attention_get_act_context` prints the every-act sections and then each kind's sections, each once, reading live files on every call; a section changed since its mark is printed as it reads now, marked so. This is an explicit audit/comparison operation.
- **Task startup and step selection**: `memar attention_get_task_init_context` prints the plan and a bounded index (paths and headings), not the section bodies. Before a step, Agency selects governing sections by subject; the agent reads only those sections it needs for that step. Agency widgets may compose a step-specific bag.
- **Governance report**: `memar content_check` reports an entry whose link or anchor resolves to nothing, whose mark is missing or differs from its section's current hash, a list whose word names no kind, and a drop that drops nothing, has no reason, or names an every-act section.

The composer reads this folder and a project's declared places, and `acts.py` names no section (tasks 20261016-T135247Z-13740 and 20261016-T135247Z-15984). A project's drop is shown in a full-list audit where the passage stood and counted on its first line and in `memar content_check`'s summary line; a declared folder that does not exist is said on the first line.

## Scope
Memar's checkout, whose lists index curated sections for every project's tasks, software or not; and each project's declared places, whose lists add to Memar's or drop from that index for that project's tasks only.

## Keep it or drop it
A project keeps Memar's index as it is, adds sections of its own or passages of Memar the lists omit, or drops one of Memar's indexed passages with its reason. The sections of `normative_references-every_act.md` are the exception: the owner rules (2026-10-16) that no project may drop them from the index. They remain subject to per-step selection; the full-list audit prints them whatever a project's lists say. When what a passage governs leaves Memar for another repository — git and file-system details for an organization's own — the entries naming it move between lists, and nothing in the governed document changes.

## The format, and when it changes
The lists are Markdown, provisionally. [A Fact in Code Is Written Once](../../../../../modules-plugable/knowledge/documentation/documentation/documentation.md#a-fact-in-code-is-written-once) presumes a fact is code, and in Memar that code is Khayyam; a list is code by that section's questions 1 and 3, and is written in Markdown for three reasons, each a fact about today: nothing that reads the lists parses Khayyam, so a Khayyam list would be a source no tool takes; an entry is a link into a Markdown document, which in Markdown renders, is counted by `memar content_backlinks` and is checked by the anchor check with no new parser; and a person reviews a list on the published repository, where Markdown renders. The format changes:
1. when the Khayyam toolchain parses declarations the scripts or the Memar server read, so a list can be a Khayyam declaration the same tools take as a source — which removes the first reason, and with it the override;
2. when the Memar server keeps the lists as edges of its graph, from an act to a section, so the file becomes an export of what the server holds rather than its source;
3. when an entry needs more fields than one line carries, such as a scope, a condition or a date.

## What this rule does not claim
- It does not claim that the lists hold everything that governs a step: the governing documents of a step's subject are still found by searching for its terms, as the Memar skill says.
- It does not claim that a section a list omits binds nothing; it claims that the lists index a curated set of potentially governing sections, and the step subject determines which listed sections apply.
- It does not define the kinds of act or their words; `acts.py` does.
- It does not claim the every-act sections are derived from Cognition's model; they stand by the owner's ruling, stated in their list with its reason.

## Names are provisional
Every name this rule introduces — `normative_references`, `every_act`, the list file names, the preference key — is provisional by the owner's ruling (2026-10-16) that choosing a name is never finished and improving one is a standing task; task 20261016-T135248Z-22376 studies and decides them, and leaves the `TODO` that [A Name an Agent Doubts](../../../../../modules/mind/terminology/terminology.md#a-name-an-agent-doubts) asks for beside each name it keeps in doubt.
