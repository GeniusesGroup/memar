---
Title: "Config"
Labels: Draft
Start Date: 2026-12-09
---
# Config

## Abstract
**Config** owns compile-time configuration declarations in Memar: typed parameters that shape a system's behavior when its artifact is compiled and composed, rather than through runtime mutation. It applies [Type → Structure Is Fixed by Definition](../../math/type/type.md#structure-is-fixed-by-definition) and [Immutable Infrastructure](../software/immutable_infrastructure/immutable_infrastructure.md) to configuration: every configuration concept is declared as its own `Config_*` type, marked with the [`config`](labels/Config.py) label, and bound into the built artifact at compile time.

## What config is
- **Compile-time behavioral binding, not runtime state.** A configuration type names a choice or policy that determines how an artifact behaves once built (for example, [`Config_Codec_Format_Policy`](../codec/codec/config/config-codec-format-policy.kh) and [`Config_Codec_Adjunct_Mode`](../codec/codec/config/config-codec-adjunct-mode.kh)). Changing a configuration value builds and deploys a new artifact rather than mutating a running instance.
- **Typed and self-describing.** Every configuration concept is a declared Khayyam type with [`Details`](../../math/type/protocol/detail.kh) metadata, never an untyped bag of keys or ad-hoc runtime flags.
- **Labelled as content, not defined by folders.** Configuration declarations belong to their owning module as content units carrying [`Label_Config`](labels/Config.py) (`config`).

## Rules
- [Config Declaration](rules/config-declaration/config-declaration.md) — one `Config_*` type per content unit, carrying the `config` label, bound at compile time under immutable infrastructure.
