---
Title: "Config Declaration"
Labels: Draft
Start Date: 2026-12-09
---
# Config Declaration
A rule of this repository, held for [Config](../../config.md). It governs how a module declares compile-time configuration that affects system behavior under [Immutable Infrastructure](../../../software/immutable_infrastructure/immutable_infrastructure.md). It applies to content units independent of storage layout ([Storage Model ≠ Content Model](../../../../knowledge/knowledge.md#storage-model--content-model); [No File Concept Outside the Filesystem](../../../../../modules-plugable/computer/memory/filesystem/rules/no-file-concept/no-file-concept.md#the-rule)).

## The rule
- **Each configuration concept is declared as its own Khayyam content unit belonging to its owning module and carrying the [`config`](../../labels/Config.py) label (`Label_Config`).** Configuration is not hidden inside `protocol` contracts, services, realizations, or an untyped bag unit.
- **One configuration type per content unit.** Every configuration abstraction or choice value has its own content unit named for that concept, obeying [One Type per File](../../../../math/type/rules/one-type-per-file/one-type-per-file.md) (for example `Config_Codec_Format_Policy` and `Config_Codec_Adjunct_Mode`).
- **Configuration type names carry the `Config_` prefix.** Name configuration types `Config_<Domain>_<Concept>` (replacing legacy abbreviated `CNF_` constants and paralleling `Error_`, `Observer_`, and `Mutator_`).
- **Every configuration type carries [`detail.kh`](../../../../math/type/protocol/detail.kh) methods** (`Domain`, `Summary`, `Overview`, `DevActionNote`) and obeys [No Comments in Code](../../../../math/type/rules/no-comments-in-code/no-comments-in-code.md).
- **Compile-time binding only.** Configuration values are resolved when the artifact is composed and compiled; changing configuration produces a new artifact rather than mutating a running instance ([Immutable Infrastructure](../../../software/immutable_infrastructure/immutable_infrastructure.md)).
- **Transitional tree projection.** Where a checkout projects content units onto a filesystem tree, units carrying the `config` label are placed under the owning module's `config/` directory; the directory is a storage projection, not the definition of configuration.

## Why it exists
Configuration parameters shape system behavior across modules, yet mixing them into `protocol` contracts blurs runtime data contracts with compile-time artifact choices, and scattering ad-hoc `CNF_*` constants hides them from review and tooling. Giving each configuration concept its own `Config_*` type and `config`-labelled content unit makes compile-time choices first-class, searchable, and consistent with immutable infrastructure (owner ruling, 2026-12-09).

## Keep it or drop it
An organization that does not follow immutable infrastructure may bind configuration at runtime; within Memar's reference governance, keeping compile-time configuration separate from runtime protocols prevents runtime drift.

## What this rule does not claim
- It does not prescribe a manifest syntax or build-tool transport for supplying configuration values at compile time.
- It does not forbid runtime domain data that selects among already-compiled capabilities ([Immutable Infrastructure → The Principle](../../../software/immutable_infrastructure/immutable_infrastructure.md#the-principle)).
- It is enforced by no automated check today.
