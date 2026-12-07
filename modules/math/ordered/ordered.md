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
Membership follows [Math → Realization membership](../math.md#realization-membership). Equal and the comparison operator set are declared under [Boolean](../boolean/boolean.md) protocol (Equal's home); this module composes that set for ordered carriers.

## Explanation

`Ordered` composes `ComparisonOperator`. Boolean truth composes `Equal` alone and is not an Ordered carrier. `Signed`, `Unsigned`, and `Float` compose `Ordered`. Individual width capsules may still declare Equal methods without yet composing Ordered themselves.
