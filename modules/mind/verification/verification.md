---
Title: "Verification"
Labels: Draft
Start Date: "2026-12-09"
---
# Verification

## Abstract
**Verification** is the cognitive process of independently testing a [`Reasoning_Outcome`](../reasoning/protocol/reasoning-outcome.kh) against attached formal language validators, premise support, governing rules, leave-aside anti-bleed bounds, and [Cognition's 10 Standards](../cognition/cognition.md) — separated cleanly from generating the outcome.

## Explanation

### Why Verification Unlocks Compact Cognitive Foundations
Generation and verification are computationally asymmetric. Pairing a compact cognitive foundation with an independent [`Verify_Reasoning_Outcome`](services/verify-reasoning-outcome/protocol/verify-reasoning-outcome.kh) gate — which delegates formal syntax and structural validation deterministically to attached [`Language_Pack`](../language/protocol/language-pack.kh) validators (such as Khayyam's compiler gate) and checks premise entailment and rule compliance — produces higher reliability than monolithic trillion-parameter memorization. Verdicts use concrete primitives under `primitive/`: [`Passed`](primitive/passed.kh), [`Failed`](primitive/failed.kh), and [`Unverifiable`](primitive/unverifiable.kh).
