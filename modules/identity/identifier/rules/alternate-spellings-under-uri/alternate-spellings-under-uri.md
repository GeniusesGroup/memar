# Alternate Spellings Resolve Through URI
A rule of this repository, held for [Identifier](../../identifier.md).

## The rule
- **A retained subject's identity is minted and compared only through that subject's `<Subject>_Identifier`, which composes [Identifier](../../protocol/identifier.kh).** Domains do not mint a second identity from a string, another module's identifier, or an alternate spelling.
- **An alternate spelling of an identity is owned under `modules-plugable/uri/`.** Its URI protocol defines valid syntax; lookup binds the parsed spelling to the existing `Identifier`.
- **A URI spelling that resolves to a retained subject is associated directly with that subject's `Identifier` under [`modules-plugable/uri/identifier-uri`](../../../../../modules-plugable/uri/identifier-uri/identifier-uri.md).** The association does not mint or replace identity.

## Why it exists
An alternate spelling is a route to an existing identity. If each subject domain mints or stores its own string-to-identity mapping, the system gains competing identity mechanisms and consumers must know which one to use. Keeping syntax and association in URI modules leaves subject identity with its one Identifier contract.

## What this rule does not claim
- It does not itself rewrite every existing importer; domain migrations apply the rule when those surfaces are converted.
- It does not forbid preserving historical bytes; it forbids minting a second identity or maintaining a private alias-resolution API in a subject domain.
