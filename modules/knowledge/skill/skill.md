---
Title: "Skill"
Labels: Draft
Start Date: "2026-12-09"
---
# Skill

## Abstract
**Skill** is an acquired capability that an agent possesses through learning, training, or experience — enabling reliable performance in a domain or activity (such as driving a vehicle, conducting formal proof, or designing modular software). A document, prompt, or short text file is **not** a Skill.

## Distinction: Content → Practice → Skill
Memar separates three concepts that external agent ecosystems routinely conflate (see also [`.agents/skills/README.md`](../../../.agents/skills/README.md)):
```
Content → Practice → Skill
```
- **Content**: an authored, addressable record (specification, rule, manual, worked example, protocol).
- **Practice**: an explicit `Content` describing how a class of reasoning, engineering, or operational activity is to be performed — from which a `Skill` may gradually emerge. Host-tool interoperability files such as `SKILL.md` are projections of a **Practice**, not Skills.
- **Skill**: the genuine capability possessed by a human or computational agent (for example, driving a car or driving a truck, where cognitive decisions emit executable command `Content`s such as steering angle or speed adjustments onto a target `Timeline`).

## Model
- `(knowledge)-[:---]->(skill)`
- Identifier & observer contracts: [`Skill_Identifier`](protocol/identifier.kh), [`Observer_Skill_Identifier`](protocol/identifier.observers.kh), [`Skill_Model`](protocol/model.kh).
- Proficiency & classification candidates: [`edges/skill/skill.md`](edges/skill/skill.md).
- Group membership requirements: [`management/group/edges/membership-term-skill`](../../management/group/edges/membership-term-skill/membership-term-skill.md).

## Policies & Refusals
- **Refused — Short Prose File as Skill**: Calling a short prompt or markdown file a "skill" confuses explicit `Practice` documentation with acquired capability.
- **Refused — Hidden Session State (`Active Skill ⇒ Tools Loaded`)**: Following task `20261125-T084015Z-11372`, activating a Practice or Skill never creates hidden chat/session state over a stateless `Transform`. Explicit Practice `Content`s, `Rule`s, and validator `Service`s targeting a `Skill_Identifier` are packaged into a [`Capability_Pack`](../../mind/learning/protocol/capability-pack.kh), compiled once into a cached [`Compiled_Capability_Artifact`](../../mind/learning/protocol/compiled-capability-artifact.kh), and attached declaratively per stateless `Reasoning_Step` via Graph-backed Attention.
