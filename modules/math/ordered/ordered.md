---
Title: "Ordered"
Labels: Draft
Start Date: 2026-12-06
---
# Ordered

## Abstract
This module owns the concept of an **ordered carrier**: a value space that admits the comparison relations grouped by `ComparisonOperator`.

## Introduction

### Motivation
Forcing Greater/Less onto Boolean truth, or leaving ordered comparison without an owner, collapses distinct contracts.

### Methodology
Membership follows [Math → Mathematical identity and realization](../math.md#mathematical-identity-and-realization). Equal and the comparison operator set are declared under [Boolean](../boolean/boolean.md) protocol (Equal's home); this module composes that set for ordered carriers.

## Explanation

`Ordered` composes `ComparisonOperator`.

### Element ordering
`Element_Ordering` compares pairs of `Container_Element` values and returns `Ordering`. For the values in a Sequence operation, it is a total preorder: it compares every pair, is reflexive, and is transitive. Values with the Equal outcome are equivalent under that relation; they need not be identical values. Boolean truth composes `Equal` alone and is not an Ordered carrier. `Whole`, `Integer`, `Rational`, and `Real` are ordered number domains. `Signed` and `Unsigned` describe sign/range properties and do not by themselves assert a total order. Binary and decimal floating-point formats define ordinary comparisons for comparable values, while NaNs remain unordered and therefore do not claim this total-order abstraction. Individual width capsules may still declare Equal methods without yet composing Ordered themselves.
