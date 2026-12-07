---
Title: "Quantum"
Labels: Draft
Start Date: 2026-12-06
---
# Quantum

## Abstract
This module owns **quantum logic**: the propositional structure in which propositions correspond to closed subspaces (or projections) of a Hilbert space and form an orthocomplemented orthomodular lattice. Distributivity of meet and join, which Boolean algebra requires, fails in general.

## Introduction

### Motivation
Classical Boolean laws silently mis-state quantum propositions. Compatibility (simultaneous decidability) is part of the subject: only compatible families recover a Boolean fragment. Without a separate owner, those facts have nowhere to bind.

### Methodology
The subject is the Birkhoff–von Neumann orthomodular tradition. Membership is mathematical under [Math → Realization membership](../math.md#realization-membership).

## Explanation

Meet, join, and orthocomplement on quantum propositions are not Boolean conjunction, disjunction, and negation under another name: the lattice is orthomodular and typically non-distributive. Sameness of quantum propositions is named here (`Quantum_Equal`), not borrowed from Boolean `Equal` or `Equivalence`.

### Requirements the protocols must keep
- **Orthomodular lattice.** `Orthomodular_Lattice` composes `Quantum_Meet`, `Quantum_Join`, and `Orthocomplement`. A realization that restores full distributivity of meet over join has left this module for Boolean (or a Boolean fragment of compatible propositions).
- **Compatibility.** `Compatible` names when a family of propositions may be treated together as a Boolean subalgebra. Without it, classical connectives must not be assumed.
- **Own sameness.** `Quantum_Equal` is this algebra's equality of propositions; do not import Boolean `Equal` or `Equivalence` for that role.
- **Proposition owner.** `Quantum_Proposition` composes the lattice, compatibility, and quantum sameness. Further physical structure (Hilbert spaces, operators, simulation) stays outside this module.

Hilbert-space analysis, dynamical operators, and physical simulation are not this module’s subject. Classical two-valued algebra remains under [Boolean](../boolean/boolean.md).
