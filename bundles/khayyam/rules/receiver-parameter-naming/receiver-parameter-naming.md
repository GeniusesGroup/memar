---
Title: "Receiver Parameter Naming"
Labels: Draft
Start Date: 2026-09-29
ID: "497403"
---
# Receiver Parameter Naming
This is the rule for the name of the receiver parameter in a Method signature. It is a governance rule of this repository: the [Khayyam guide](../../../../modules/computer/khayyam/khayyam.md#declaration-and-call-groups) states that the receiver identifier is an ordinary parameter name, while this rule states what this repository suggests.

## The rule
The owner parameter in `(self {owner})` may use any identifier the grammar accepts. This repository suggests `self` as the name, so method bodies reference the receiver consistently and readers recognize the owner parameter at a glance.

## Why it exists
The owner group makes the receiver Type explicit ([Khayyam → Declaration and call groups](../../../../modules/computer/khayyam/khayyam.md#declaration-and-call-groups)); the language does not reserve a spelling for its parameter. A single conventional name reduces friction when moving between files and when tooling generates method bodies.

## Keep it or drop it
An organization may require `self`, forbid it, or use another convention (`this`, `receiver`, a domain-specific name). The grammar is unchanged either way.

## What this rule does not claim
- It does not claim the grammar requires `self` or any particular owner name.
- It does not govern method names on the receiver; those are the [method verb phrases rule](../method-verb-phrases/method-verb-phrases.md) and [receiver method names rule](../receiver-method-names/receiver-method-names.md).
