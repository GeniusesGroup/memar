---
Title: "Type Include"
---
# Type Include

## Abstract

Type Include is a relation through which a source unit refers to a Type defined elsewhere. It makes an existing Type available by its declared name and does not create a second Type identity.

## Type identity

An included Type keeps the `Type_Identifier` of its defining Type declaration. The name used by a consumer is a source-level reference to that Type; it is not an instance identity, a Variable identity, or a new Type identity.

For example, if `URI` is defined once and included in two source units, both inclusions refer to that same Type. A distinct Type identity requires a distinct Type declaration, such as a child Type that explicitly relates to `URI`.

Type Include does not establish a runtime value, binding, or reference. Construction and runtime reference behavior are separate concerns owned by their respective domains.

## Khayyam realization

Khayyam expresses Type Include with the `in` declaration form. [time-point.kh](../../time/time_point/protocol/time-point.kh) contains actual Type Include declarations. The form names one Type and a source URI used to locate its declaration. The language-level relation and its source form are described in [Khayyam's Type Include syntax](../../computer/khayyam/khayyam.md#type-references-and-inclusion). URI resolution, dependency selection, and distribution are outside this Type relation. [Modularity](../../knowledge/modularity/modularity.md#dependencies-between-modules-and-projects) owns project dependency decisions, and the actual Khayyam toolchain's address rules are stated in the [Import Address rule](../../../bundles/khayyam/rules/import-address/import-address.md#the-rule).

### Inclusion Is Not Module Definition

Including a Type does not declare the source file, directory, package, or repository to be a Module. Module identity and responsibility are independent concepts; the URI is a way for a project or tool to locate the included declaration.

### Naming Without Package Context

The consumer refers to the included Type by a source name. A package or directory prefix is not part of the Type identity unless the source language or project model explicitly defines it as such. Organization-level naming conventions remain the organization's decision.

### When Two Included Names Collide

Two included declarations can have distinct Type identities even when a source context cannot distinguish their names. Khayyam's current inclusion form does not provide an alternate local name. The resulting name-resolution behavior is a language/tooling question; a collision does not prove that Type identities are globally unique or that the concepts themselves are duplicates.

## Naming and collisions

Type Include does not by itself create a second Type or a local alias identity. A consuming source uses the name declared for the included Type. When independently owned Types use the same name in one source context, the collision is a naming and modeling question; it does not make those Type identities equal.

The language's available spelling for inclusion and the absence of an alternate-name form belong to its syntax contract. They do not define the identity model of Type Include.
