---
Title: "Boolean"
Labels: Draft
Start Date: 2026-12-06
---
# Boolean

## Abstract
This module owns **Boolean algebra**: Boole’s combinatorial system over propositions — combining them with AND, OR, IMPLIES, EXCEPT, and NOT — and the two-valued interpretation of that system. The capsule of one truth value is not the same thing as that algebra.

## Introduction

### Motivation
Treating Boolean as only `true`/`false`, or as a catch-all home for every logic, collapses distinct algebras into one contract and forces foreign laws (graded truth, non-distributive quantum propositions, process-control outcomes) onto classical two-valued structure.

### Methodology
Membership follows [Math → Realization membership](../math.md#realization-membership). The split between a truth-value capsule and Boolean truth is the same split [Math](../math.md#the-number-tower) already states for widths versus their concepts.

## Explanation

Boolean algebra here is the classical two-valued case. Primary connective names match familiar spellings (`AND`, `OR`, `NOT`, `XOR`, `NAND`, `NOR`, `XNOR`, `EXCEPT`, `IMPLIES`); traditional Latin names (`Conjunction`, `Disjunction`, `Negation`, …) are Abbreviation on those types. Each connective’s contract lives in its own protocol file; `Boolean` composes those contracts and does not redeclare their methods (composition-not-duplication). Capsules such as `Bool` realize the methods.

Material IF THEN is `IMPLIES`. Propositional ↔ is `Equivalence` (no `Logic_` prefix). Value sameness is `Equal` — not Equivalence. `ComparisonOperator` (Equal, Greater_Than, Less_Than, Three_Way_Comparison → `Ordering`) is declared here beside Equal; [Ordered](../ordered/ordered.md) composes it. Boolean truth composes Equal alone, not ComparisonOperator.

N-ary reduction combinators over sets of Boolean propositions satisfy [`Boolean_Combinator`](protocol/combinator.kh) and are declared as concrete primitive capsules under `primitive/`: [`All`](primitive/all.kh) (universal conjunction / n-ary AND), [`Any`](primitive/any.kh) (existential disjunction / n-ary OR), and [`None`](primitive/none.kh) (negated disjunction / n-ary NOR).

Process progression and preferred-form branches (`True.OnTrue`, `False.OnFalse`) belong to [control flow](../../process/control-flow/control-flow.md).

Other propositional algebras — quantum, fuzzy, and any later sibling — state their own laws in their own modules.
