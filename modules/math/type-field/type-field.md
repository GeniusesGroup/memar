---
Title: "Type Field"
---
# Type Field

## Abstract

Type Field defines the Field role and the shared Fields collection contract for Types that expose members.

## Field

[Field](protocol/field.kh) is an Abstraction composed from the Variable role. It lets a Type describe a Variable Type as one of its members while the Variable Type retains its identity in the Type domain.

## Fields

[Fields](protocol/fields.kh) composes the generic [Container_Iterate](../../computer/adt/container/protocol/iterate.kh) contract. The owning Type selects the generic Container_Element and defines what its membership means.

Capsule, Graph, and File_Metadata use the same Fields contract. Their owning Type defines the elements it exposes and the operations that act on them. Container_ElementIndex identifies a traversal position.

## Ownership

Type Field owns the Field role and Fields contract. Type identity belongs to Type. Capsule, Graph, and File_Metadata own the meaning and behavior of their respective member collections. Runtime construction, memory references, and persistence formats belong to their applicable runtime, memory, and Codec contracts.
