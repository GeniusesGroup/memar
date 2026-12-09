---
Title: "A Domain Identifier Composes Identifier"
Start Date: 2026-11-17
---
# A Domain Identifier Composes Identifier
A rule of this repository, held for [Identifier](../../identifier.md). It applies wherever a domain names a retained subject. The owner ruled it on 2026-11-17, correcting the earlier practice of passing that subject as `MemoryAddress` or as the shared `Identifier` itself.

## The rule
- **A domain names its retained subject with one abstraction, `<Subject>_Identifier`, which composes [Identifier](../../protocol/identifier.kh).** The composition is how the type shows that it follows this module. `Group_Identifier` is the form. `Identifier_<Subject>` is not this convention and must not be introduced. **Thing is the foundational identity domain and uses the shared `Identifier` directly; it adds no `Thing_Identifier` wrapper.** Every other domain uses one suffix form consistently for its identifier types. A domain declares that type once, in its own protocol file, and that file introduces no second abstraction. The observer of a domain-specific identifier is declared once beside it; Thing uses the shared `Observer_Identifier`.
- **A collection of those identifiers is another file and another abstraction, `<Subject>_Identifiers`.** It composes the container's element access and count; it does not declare `Count` again and it does not take a capsule such as `W32` as a position ([A Collection Composes the Container](../../../../math/container/rules/collection-composes-container/collection-composes-container.md)). The element composes `Container_Element`, so the container's element is that identifier. The collection's observer lives beside the collection, and it returns `<Subject>_Identifiers`.
- **Every other abstraction adds that observer, or that type, to itself.** A request, a response, an edge record, or a neighbour composes the observer. It does not take the subject as an argument of a method, and it does not declare a second getter that returns a shared or foreign identifier for that subject. Callers name `<Subject>_Identifier`. They do not name `Identifier` for that subject.
- **One retained thing has one identity value.** A lens on that thing does not mint a second one. Two domain types may both compose `Identifier` and still carry that one value: the type names whose subject it is, and the value is not minted again. A second `Generate` for the same thing is a second identity and is refused.
- **`MemoryAddress` is not that identity.** It is the address module's name for a place. A domain does not import it in order to name its subject. Minting a subject is `Generate` on the domain identifier, which it has by composing `Identifier`, not the address module's mint.
- **Another module's subject type is not this subject's identifier.** A type alias to another module's identifier, or a getter whose result is another subject's identifier, does not become the composition of `<Subject>_Identifier`. The subject's identifier composes `Identifier`. The other module is named by this domain's model, which composes that module's model: `Timeline_Model` composes `Group_Model` (spelling of those compounds: [Identifier Naming](../../../../../bundles/khayyam/rules/identifier-naming/identifier-naming.md)). It does not compose that module's identifier observer. A stored record's key is that module's `Record_Identifier`, which composes `Identifier`.

## Why it exists
Services written before 2026-11-17 took a group's location and a member's identity as untyped method arguments, and later services still returned a location from a getter declared on the request. Both forms hide which module the subject follows, and they let two services invent two names for one identity. The owner called the argument form a method this repository does not use: the type and its observer are declared once, and every other abstraction adds them.

## Keep it or drop it
An organization may pass a shared address type as a method argument and remain outside this rule, at the cost that a caller cannot see which subject an argument is, and that each domain grows a private id beside the one generator.

## What this rule does not claim
- It does not remove `MemoryAddress` from the address module, and it does not make an address into an identifier.
- It does not let a domain redeclare `Generate`, `Equivalence`, or the other members of `Identifier`. Those come by composition.
- It does not by itself rewrite every existing parameter. Each domain's services are that domain's correction, and they follow this rule when they are written.
- It does not turn a role into a second identifier. An owner edge observes the user's identifier. That observer returns `User_Identifier`. The alias this rule moves is the one that typed a subject with another module's identity type.
