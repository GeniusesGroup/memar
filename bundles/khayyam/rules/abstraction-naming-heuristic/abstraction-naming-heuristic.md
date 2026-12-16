---
Title: "Abstraction Naming Heuristic"
Labels: Draft
Start Date: 2026-09-29
ID: "497401"
---
# Abstraction Naming Heuristic
This is the rule for how an abstraction name should frame a domain concept rather than a technical capability. It is a governance rule of this repository, companion to the [identifier naming rule](../identifier-naming/identifier-naming.md).

## The rule
An abstraction name should frame the concept the abstraction owns. Domain-role names such as `Reader`, `Writer`, and `Repository` are preferred when they name the subject. A capability name such as `Cloneable` or `Readable` is appropriate when the abstraction itself is the reusable capability contract composed by domain types; it need not be disguised as a domain entity. Names such as `Filterable` remain discouraged when they add a generic technical wrapper beside the domain type instead of naming an owned contract. This heuristic recommends domain-concept framing, not casing or separator patterns; PascalCase is not a Khayyam language requirement.

## Why it exists
Abstractions are pure behavioral specifications ([Type Abstraction](../../../../modules-plugable/mind/language/programming/khayyam/khayyam.md)); their names are what the rest of the sources must write. A blanket ban on capability names obscures contracts whose subject is capability itself. The distinction is whether the abstraction owns a reusable contract composed by domain types, or merely adds a generic technical wrapper beside a domain type.

## Keep it or drop it
An organization may require capability-style abstraction names, forbid them outright, or apply this only in public API surfaces. This repository applies the heuristic repository-wide as convention, not as a compiler gate.

## What this rule does not claim
- It does not claim the grammar rejects capability-framed abstraction names.
- It does not claim every `Filterable`-shaped name is wrong — only that this repository discourages the pattern by default.
- It does not govern capsule names, method names, or variable names; those live under sibling rules.
