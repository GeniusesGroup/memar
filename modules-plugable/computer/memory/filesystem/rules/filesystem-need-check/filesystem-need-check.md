---
Title: "Filesystem Need Check"
Labels: Draft
Start Date: 2026-11-23
---
# Filesystem Need Check
A rule of this repository, held for [the filesystem](../../filesystem.md). It applies when filesystem resources become a proposed premise of a system or of one of its concerns.
## The rule
- **Run a need check whenever a design introduces files, directories or paths, selects a filesystem substrate, inherits a filesystem choice, or turns an external tool's file requirement into an architectural premise.**
- **Check one independently responsible concern at a time.** The same system may need filesystem semantics for one concern and a different protocol for another.
- **Assess the concern along these dimensions:**
  1. Identify whether the retained subject is opaque bytes or semantic, relational knowledge. A byte container can fit filesystem semantics; a file boundary does not define the meaning of knowledge ([File: An Artificial Knowledge Boundary](../../filesystem.md#file-an-artificial-knowledge-boundary)).
  2. Identify whether callers find the subject by a known location or by meaning, attributes or relationships. A path is a location projection; it does not replace semantic discovery ([Path-Based Discovery vs. Semantic Discovery](../../filesystem.md#path-based-discovery-vs-semantic-discovery)).
  3. Identify whether the concern needs a point-in-time global snapshot or a history of decisions, rationale and discussion ([The Repository State Snapshot Fallacy](../../filesystem.md#the-repository-state-snapshot-fallacy)).
  4. Identify whether containment is a genuine single-parent hierarchy or whether subjects have multidimensional membership ([Directory as Tree: A Flawed Classification Model](../../filesystem.md#directory-as-tree-a-flawed-classification-model)).
  5. Identify external path requirements from tools, operating systems or boot processes. Satisfy those requirements with a filesystem projection at the boundary when the domain model has different semantics ([File/Directory as UI Projection, Not Domain Model](../../filesystem.md#filedirectory-as-ui-projection-not-domain-model)).
  6. Identify the smallest substrate capability that satisfies the concern. A filesystem is an optional runtime capability, not a universal requirement ([Unikernel Criticism of Mandatory Filesystem Layers](../../filesystem.md#unikernel-criticism-of-mandatory-filesystem-layers)).
- **Choose filesystem resource semantics only for concerns whose requirements call for them.** The dimensions inform the decision; they are not a score for the system as a whole.
## Why it exists
File and directory semantics can be useful for byte storage, location-based discovery, hierarchy and external interoperability. They can also constrain a model when the stored subject is semantic, relational or organized by a different structure. Checking each concern keeps a useful projection available without making its layout the source of another domain's model.
## What this rule does not claim
- It does not ban filesystem use; a concern may satisfy the check.
- It does not select the storage model or protocol for a concern that does not need filesystem semantics.
