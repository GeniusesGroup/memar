---
Title: "Khayyam Rule — Orphan Extension"
Labels: Draft
Start Date: 2026-09-29
ID: "497408"
---
# Khayyam Rule — Orphan Extension
Khayyam's rules live one rule per folder under [`bundles/khayyam/rules/`](../README.md). This is the repository's governance for **who may attach methods to a type**. Syntax allows attachment wherever a unit includes the type ([Modularity in Khayyam → Inclusion Is Not Module Definition](../../../../modules/computer/khayyam/modularity/modularity.md#inclusion-is-not-module-definition)); [Khayyam → Separation of Syntax and Governance](../../../../modules/computer/khayyam/khayyam.md#separation-of-syntax-and-governance-a-principle) keeps that grammar open. This rule states Memar's ownership test. It does **not** define Module by storage layout: Module is [Modularity](../../../../modules/knowledge/modularity/modularity.md)'s; `in` names a URI ([Import Mechanism](../../../../modules/computer/khayyam/khayyam.md#import-mechanism-in)); filesystem words are not part of this rule's meaning ([no-file-concept](../../../../modules-plugable/computer/memory/filesystem/rules/no-file-concept/no-file-concept.md#the-rule)).

## The rule
A method may attach to a type **T** only when its declaring **content unit** **U** satisfies all of:

1. **Membership** — **U** is a content member of the module that owns **T** ([One Owner](../../../../modules/knowledge/modularity/rules/one-owner/one-owner.md#the-rule); [Modularity → Content membership](../../../../modules/knowledge/modularity/modularity.md#content-membership-owed)).
2. **Inclusion** — **U** is in that module's published composition for **T** (reachable through the composition's `in` graph for consumers of that composition).
3. **Authorized split** — either **U** is **T**'s primary declaring unit, or **U** carries a **declared companion family** whose home already authorizes that split (human-facing / locale — [Type Metadata Carrier](../../../../modules/computer/type/rules/type-metadata-carrier/type-metadata-carrier.md); observers/mutators — [ADT](../../../../modules/computer/adt/rules/observer-mutator/observer-mutator.md); bindings — [Binding Declarations](../binding-declarations/binding-declarations.md); format adjuncts — [Codec format-adjuncts](../../../../modules/computer/codec/rules/format-adjuncts/format-adjuncts.md)).

**Forbidden:** a unit that is not a member of **T**'s owning module attaching methods to **T** (including a foreign module that merely `in`-includes **T**). That is hidden behavior acquisition — the same class of problem [Explicit Behavior Ownership](../../../../modules/computer/type/type.md#explicit-behavior-ownership) rejects. **Repair:** composition with explicit delegation (a local capsule that owns the new behavior), not a grammar ban and not silent promotion.

Companion units are content of those families; any storage name that carries a facet key is a filing convention, not the ownership test.

How membership is recorded is Modularity's. Until membership is queryable, this rule is normative for readers and authors; tooling that cannot evaluate membership does not claim enforcement and does not invent a storage-adjacency substitute.

## Why it exists
Methods that appear on a type without a visible owner in that type's module are hidden behavior acquisition. Drawing the line by storage adjacency was storage leakage under [Storage Model ≠ Content Model](../../../../modules/knowledge/knowledge.md#storage-model--content-model). Ownership is content/module membership plus composition inclusion.

## Keep it or drop it
An organization may allow foreign attachment for adapters, test doubles, or generated glue. This repository's reference governance does not.

## What this rule does not claim
- It does not claim the grammar forbids attaching methods in a unit other than **T**'s primary declaration.
- It does not define how Module records membership (Modularity).
- It does not claim a storage layout, directory, or path adjacency is the ownership test.
- It does not claim the compiler participates; enforcement, when membership is queryable, is linter/framework governance.
