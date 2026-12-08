# Skills
This folder holds agent practices. The name `skills/` and the `SKILL.md` filename are kept for interoperability with the current AI ecosystem rather than as Memar's own terms: a **skill** is a capability an agent possesses, acquired through learning or experience, and a document cannot literally be one. What these files contain are **practices** — explicit descriptions of how a kind of reasoning or task is to be performed — from which the corresponding skill may gradually emerge:
```
Content → Practice → Skill
```

The word *practice* is closer to the intended meaning than *skill*, but it is not perfect: a practice describes an established way of approaching a task without implying its reader already has the ability, where a manual teaches and an experienced practitioner performs. These words overlap in everyday use and differ across communities and industries, so where the label is ambiguous the definition decides ([Terminology → The Default Meaning of an Unreferenced Term](../../modules/mind/terminology/terminology.md#the-default-meaning-of-an-unreferenced-term)).

Memar exposes a single practice in this folder, [`memar/`](./memar/). Splitting it into peer skill packs has been tried and rejected: a project's knowledge is one continuous mental model, and a Skill file is a projection of access into a host tool rather than a partition of that model ([Knowledge → A Project Carries One Continuous Mental Model](../../modules/knowledge/knowledge.md#a-project-carries-one-continuous-mental-model)). What a Skill file may contain — its front matter, progressive disclosure, bundled resources, writing style — is specified in [Documentation → Practice](../../modules-plugable/knowledge/documentation/practice/practice.md) and is not restated here; the format that specification was adopted from is documented at [agentskills.io](https://agentskills.io/specification).

The scripts that install this configuration into a project or into an agent app are [install.sh](../scripts/install.sh) and [install.ps1](../scripts/install.ps1); read each file's opening comment and `--help` before running it.

## Known Problems of the Current Skill
Recorded so they are not forgotten; the current route stays until a better one is found.

- **Solved: the skill repeated documentation.** `memar/SKILL.md` now tells agents to start from the task plan and a bounded index of governing section links. Each step uses subject search to find and read the sections that govern that step. `agency_get_act_context` prints the complete kind-wide list only for an explicit audit or comparison. The index remains declared in the content module's [Normative References](../../modules/knowledge/content/rules/normative_references/normative_references.md), with each act's list kept there.
- **Partly solved: telling the agent to read does not work.** Task startup now provides the plan and a bounded index; each step searches for its subject and opens the governing sections before acting. This lowers startup context while preserving step-specific reading. Retrieval ranks rules by textual similarity, so the agent still checks which hits govern its step and repeats the search when the subject changes.
- **The word skill is a poor name** for this concept (see above).
- **Direction under study:** the Practice documents (for example [Modeling Practice](../../modules/mind/modeling/modeling.md)) already follow the Skill front matter. Their `description` fields could be improved; the context commands already print a Practice's `description` above its first passage.
