---
Title: "Type Abstraction"
---
# Type Abstraction

## Abstract

An Abstraction is an identity-bearing Type role whose contract specifies required behavior. It composes the shared Type and Method-collection contracts in [abstraction.kh](protocol/abstraction.kh); [abstractions.kh](protocol/abstractions.kh) declares the collection of Abstraction Types.

## Identity and contract

An Abstraction has its own Type identity. Its contract identifies required Methods and may leave implementation choices open. For example, a Reader contract can require reading and closing behavior while a file reader and a network reader retain different Type identities and representations.

An Abstraction is a specification, not an executable implementation or a runtime value. Its declaration does not create an instance. A satisfying Type retains its own identity; satisfaction does not merge the Type identity with the Abstraction identity.

Composition accumulates requirements from other Abstractions. If one contract includes another, it carries the included requirements while retaining its own identity. Composition does not create a parent-Type relation between the Abstractions and does not transfer executable behavior.

Executable behavior belongs to a satisfying Type and its Method definitions. A declaration of implementation intent, where used for tooling, records a claim separate from actual satisfaction. It neither establishes satisfaction nor replaces required behavior; [Type Implements](../type-implements/implements.md) owns that tooling-facing relation.

## Structural satisfaction

Satisfaction relates an independently identified Type to an Abstraction's required Method contracts. A Type satisfies a contract when the Methods available under its declared relations meet those requirements under the applicable owner and signature-compatibility rules. A Type can satisfy more than one Abstraction, and different Types can satisfy the same Abstraction while keeping their identities.

Inheritance and satisfaction are different relations. Inheritance relates a child Type to its declared parent and makes the parent's contract available according to [Type Variable](../type-variable/type-variable.md). Satisfaction relates a Type to a behavioral requirement. A Type may satisfy an Abstraction through its own Methods, inherited Methods, or both, where the shared Method and Abstraction contracts permit it.

Structural satisfaction can recognize a Type even when its author did not record that intent. This consequence follows from a structural criterion: the declaration's Methods determine satisfaction. Intent tooling may help authors identify deliberate participation, but intent cannot turn an incomplete Type into a satisfying one.

A position whose contract names this Abstraction therefore admits a Type through its declared Methods and relations, not through the author's intent. A deliberate satisfier and one that only happens to meet the structure are indistinguishable at that position. The language's satisfaction rule does not signal which was an undertaking; any receiving-side governance or tooling policy that needs to surface that distinction belongs to the domain that owns the use, not to a second satisfaction rule ([Type Implements](../type-implements/implements.md), [Agency's `agent_for` relationship](../../rights/agency/agency.md#the-agent_for-relationship)).

A Type that satisfies an Abstraction may be used where that Abstraction's behavior is required, subject to the applicable Method-call and signature rules. This is behavioral substitution. It does not turn the value into an instance of the Abstraction, transfer identity, or imply that every position accepts every satisfying Type.

## Type relationships in signatures

A signature can relate multiple positions to the same Type identity, or name an Abstraction contract at a position where behavioral substitution is permitted. These are distinct Type relations: naming the same Type preserves a same-Type requirement, while naming an Abstraction admits Types that satisfy its contract. A same-Type relation constrains how signature positions relate; it does not define another Type or Type_Identifier for each use, nor does it imply a generic Type variable. Neither relation by itself supplies an implicit conversion, runtime identity, or construction operation.

The source notation and accepted declaration forms for expressing these relations belong to the language specification. The Type model defines the relation being expressed, not the grammar used to write it.

## Other polymorphism relations

Behavioral satisfaction is one relation among several that formal accounts classify as polymorphism. It does not establish whether a language supports parametric, ad-hoc, row, or runtime polymorphism. Each mechanism requires an explicit contract from the language, Compiler, or runtime domain that owns it.

A host-language declaration such as `Matrix<T, const N: usize>` can combine different questions. `T` may express a relation among the Types used at several positions; `N` is a compile-time fact about the matrix's shape. Layout constraints and optimization hints are also compile-time facts, not automatically Type identities or requirements for polymorphic reuse. When a language has no other way to convey such facts, its type parameters can become a general-purpose communication channel for them; that pressure reflects the missing alternatives and does not make the facts parametric behavior. Polymorphic reuse, compile-time facts, and operation rules such as dimension or unit compatibility are separate concerns. Each needs an explicit contract if the system relies on it; Abstraction satisfaction alone neither encodes nor computes those facts.

Likewise, dispatch is not selected by an Abstraction identity. The Abstraction states a required contract; Method lookup, call resolution, dispatch, and execution belong to the relevant Method, Compiler, target, and runtime contracts. A particular target's acceptance or rejection of one case is not by itself a shared Type guarantee.

## Result-position compatibility

A narrower produced result is not automatically compatible with a broader declared result merely because its Type satisfies a related Abstraction. For example, if Car satisfies Product, a Method that provides Car where its contract promises Product may be compatible only when the call contract makes that position a newly produced result and prevents the callee from observing an incompatible prior Product value. Compatibility depends on the full call contract and what the caller may observe or rely on. The names influencing and influenced do not, by themselves, establish allocation, reference passing, or write-only result semantics.

The shared Method contract does not settle these conditions. Until it does, result-position variance remains open; neither covariance nor its rejection is asserted as a universal rule. A target example cannot establish that the rule is safe for every call representation.

## Relationship to formal polymorphism

Formal classifications use terms such as parametric, inclusion, subtype, and structural polymorphism. Those labels depend on the rules and assumptions of the systems being compared. A claim that Abstraction satisfaction can be encoded by a parametric system must compare the exact Type, signature, and operational rules; the two mechanisms described here are not declared equivalent.

Tang and colleagues study encodings for particular structural record and variant systems ([OOPSLA 2023](https://doi.org/10.1145/3622836)). That result does not establish equivalence for this Type model without showing that the systems' assumptions and rules correspond.

## Examples of the relations

The distinction between an Abstraction contract and a concrete Type appears in [Binary_Floating_Point](../number/protocol/binary-floating-point.kh) and [R64](../../math/number/primitive/r64.kh): the declarations keep the computational format and the 64-bit realization as separate Type identities. The implementation-intent annotation in the realization records a tooling claim, but it does not by itself prove that every required signature is satisfied. The declared Method contracts and the applicable satisfaction check remain the evidence for that relation.

A Reader contract can require reading and closing behavior. FileReader and NetworkReader are conceptual examples of Types with different identities and representations that could satisfy that contract. An Archive operation that depends only on Reader's required behavior can accept either satisfying Type at its Reader position; the concrete Types do not need to inherit from one another or share identity. The contract neither describes a concrete reader's representation nor provides operations to construct that concrete Type.

A VersionedSerializer contract can include Serializer's requirements and add a version query. A Type satisfying the composed contract can meet both sets of requirements, subject to signature compatibility. The included contract is not a parent Type, and neither contract carries the serializer's executable implementation.

If several concrete Types need the same executable validation behavior, they can call a Method owned by a helper Type. The Abstraction can require a validation contract, but composing that requirement does not supply or share the helper's Method body; each behavior-providing Type makes its use explicit.

A Type may satisfy an Abstraction through its own Methods, inherited Methods, or both where the applicable signature rules permit it. The same Type may appear in several Method positions when the contract requires that relation; each position names the Type directly.

A behavioral contract can name concepts such as Error or Duration while leaving concrete choices such as I32, Second, or Bool to satisfying Types. The names alone do not establish conformance; the declared Method contracts do. Likewise, a Matrix multiplication can require compatible dimensions without automatically making each dimension a Type identity. Encoded byte length and the number of characters in one String are properties of a particular representation or value unless the model gives them a separate identity-bearing role. Those examples illustrate different constraints; they do not imply a single generic mechanism for all of them.

## Terms used for polymorphism

Formal literature uses several classifications. They are useful vocabulary for comparing explicit rules, not a substitute for stating this model's relations:

| Term | General question | Relation in this model |
| --- | --- | --- |
| Ad-hoc | Does operation selection vary with argument or value characteristics? | Not decided by Abstraction satisfaction alone. Overloading and implicit coercion each need their own contract. |
| Parametric | Does one contract abstract over a Type parameter? | Type parameters and Abstraction satisfaction are different mechanisms; satisfaction alone does not establish parametric polymorphism. |
| Inclusion | Can a value be used through a more general contract? | Behavioral substitution through Abstraction satisfaction, subject to call and signature rules. |
| Row or structural record polymorphism | Can a contract range over record shapes by their structure? | Not established by the Type Abstraction contract. |

These terms do not prove that inheritance, conformance, identity, and substitutability are the same relation. In particular, a formal source that uses “subtyping” for an encoding does not rename the distinct Type relations owned here.

## Validation and tooling

Satisfaction does not require a separate catalog that lists every Type meeting an Abstraction. A tool can inspect declared and inherited Method contracts to find candidates, report a missing requirement, or help an author record intent. Such assistance does not itself create satisfaction, and a suggestion is not a conformance relation. Whether and how a Compiler performs that check belongs to the Compiler contract.

## Boundaries

This role does not provide a shared default implementation, decide which concrete Types a signature accepts, select dispatch, establish a foreign calling convention, or guarantee that a particular Compiler or target implements every possible substitution. It defines the shared behavioral-contract role and its distinction from Type inheritance. Language syntax belongs to the language module; realization behavior belongs to Compiler, target, and runtime contracts.
