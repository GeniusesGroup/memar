---
Title: "Category Parameter"
Labels: Draft
Start Date: 2026-10-02
ID: 497490
---
# Category Parameter

## Current model

Khayyam Method signatures list direct Type references in the owner, influencing, and influenced groups. A group names Types, not a Type role keyword. The receiving contract determines which Type relations or type-level arguments it admits.

The Type name also identifies the activation binding for that position. This binding does not make the signature a Variable declaration, allocate a runtime instance, or imply singleton identity. Receiver and argument bindings follow the same Type-name rule.

An Abstraction belongs in a signature when callers need its shared behavior. Any Type that conforms to that Abstraction can satisfy the contract; conformance does not change that Type's identity or role. A concrete Type belongs in a signature when the contract specifically requires that identity.

A Scope or Method Type can be passed as a type-level argument where the receiving Method contract admits it. The signature names the receiving contract Type; the caller's declared Scope or Method Type supplies the admitted argument. This does not require a category keyword in the signature.

## Variable Type boundary

A Variable Type is a definition-time Type identity with one declared parent Type. It is not a runtime binding or instance. Use a concrete Variable Type in a signature only when that exact slot identity is part of the contract. Use the parent Abstraction when the contract requires behavior shared by conforming Types.

Optionality and a default value belong to the identity of the exact Variable Type. They are independent from its parent Type, from Type-use authorization, and from the method signature's choice of input or output Types.

## Language boundary

This model uses existing direct Type references and existing type-level argument behavior. It proposes no category-parameter syntax, no generic Type parameter, and no role-specific restriction on Method groups. A Type's role does not by itself imply inheritance, conformance, allocation, or runtime binding.
