---
Title: "Mind"
Start Date: "2026-12-08"
---
# Mind

## Abstract
**Mind** names the subject of Memar's modules that model cognition: the activity of systems — biological or not — whose internal states stand for aspects of their world and whose behavior is mediated by those states. This folder is a Category: a browsing namespace for those modules ([Category](../knowledge/modularity/labels/category.md)). It holds no protocol, service, or code of its own, and a module under it does not inherit meaning from the folder.

Mind is not an implementation technology, a product class, or a claim about consciousness. It does not absorb Agency, Rule, Text, Content, Modularity, or Graph; those keep their own subjects. Placement here is taxonomy for finding cognitive modules, not exclusive ownership of every concept a cognitive system uses.

## The Modules of This Category
This document stands in `modules/mind/`, the category of modules whose subject is cognition or a cognitive process or abstraction. A module belongs here when that is its subject, its specification and realization sit together as for every module, and no other category already owns that subject. What the category holds is the folders it holds; this document does not inventory them.

### Artificial Intelligence (Defined Once, Not Used as a Domain Term)
In external usage, **Artificial Intelligence (AI)** is a broad umbrella label for computational systems exhibiting some behavior associated with perception, learning, reasoning, language, or decision making. Because that umbrella conflates distinct concepts with different owners, lifecycles, and guarantees — cognitive processes, learned artifacts, stateless transformations, runtime systems, and agency — Memar defines the term once here and does not use `AI` as a module name, type prefix, or domain term across Mind's protocols. Each cognitive capability is named and modeled directly by its own module.

### Compact Cognitive Foundation & Additive External Knowledge (Parameters vs. Tokens)
External machine-learning ecosystems treat **parameters** (trillions of frozen floating-point weights memorizing facts, libraries, and programming-language syntaxes) and **tokens** (discrete symbols streamed into a context window) as two separate ontologies. In Memar's cognitive model, both are projections of one underlying phenomenon — weighted associative relations over represented knowledge units — differentiated only by operational properties (addressability, provenance, mutability/revocability, composability/precedence, and auditability).

Memar therefore rejects monolithic trillion-parameter memorization in favor of a **compact cognitive foundation + additive external knowledge** architecture:
- **Compact Cognitive Foundation**: masters foundational cognition (perception, attention, thinking's elementary operations, stateless premise-grounded reasoning, epistemic abstention via `Need_More_Material`, verification, and decision making) without baking volatile domain trivia or specific programming-language syntaxes (e.g., Python) into static weights.
- **Additive Pluggable Knowledge (Languages & Operational Skills, Compiled & Cached)**: Not only formal languages (Khayyam, Python) and expressive languages (body language under `modules-plugable/mind/language/expressive/`), but also operational and physical **Skills** (`modules/knowledge/skill/`, such as driving a car or driving a truck where cognitive decisions produce executable command `Content`s — e.g. steering angle or speed adjustments — written onto a target `Timeline`) are packaged as [`Capability_Pack`](learning/protocol/capability-pack.kh)s. Just like compiled computer software — which is compiled once from human-readable source rather than re-parsed on every service call — each `Capability_Pack` is **compiled once and cached** into a version-pinned [`Compiled_Capability_Artifact`](learning/protocol/compiled-capability-artifact.kh) (`Compile_Capability_Pack` / `Resolve_Compiled_Capability` / `Invalidate_Compiled_Capability`) for the target execution substrate (for example, pre-computed attention state or compiled rule automaton behind the adaptor boundary) and attached directly to stateless `Reasoning_Step`s.
- **Clean, Script-Fair Character Substrate ([Harf](../computer/codec/harf/harf.md))**: Where cognitive pipelines consume or emit text across diverse natural, mathematical, or expressive languages, Harf offers a script-fair, BOM-free character substrate in which every natural language is an equal 2-octet peer, language prefixes (`1sssssss`) make mixed-script homoglyph attacks detectable in O(1), and new languages or expressive symbol packs attach additively as `Language_Pack` modules under `modules-plugable/mind/language/`.
