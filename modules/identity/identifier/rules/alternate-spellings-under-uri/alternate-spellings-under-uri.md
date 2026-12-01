# Alternate Spellings Live Under URI
A rule of this repository, held for [Identifier](../../identifier.md). It closes the process gap left by task `20261114-T065749Z-15728`, which settled Identifier composition and spun `urn:memar` to `uri/memar` but did not force alternate-id resolution or retire parallel mints.

## The rule
- **A retained subject's identity is minted and compared only through that subject's `<Subject>_Identifier`, which composes [Identifier](../../protocol/identifier.kh).** Domains do not keep a second construction (`MemoryAddress`, another module's identifier type, a domain-owned text-to-identifier mint, or a graph `legacy` edge owned by Thing).
- **An alternate or earlier spelling of that identity — a URN, another URI kind, a former string id — is owned under `modules-plugable/uri/`** (Memar NID subjects beside `memar-identifier`, or a sibling module for that spelling). Lookup is parse/bind of that spelling to the Identifier value, not a Thing-owned legacy vertex.
- **A URI spelling that resolves to a retained subject is associated directly with that subject's `Identifier` under [`modules-plugable/uri/identifier-uri`](../../../../../modules-plugable/uri/identifier-uri/identifier-uri.md).** URI syntax remains with its URI protocol; the association does not mint or replace identity and introduces no Thing intermediary.

## Why it exists
Without it, each domain invents a private alias map, and Thing accumulates a junk-drawer of "earlier id" edges that duplicate what URI identification already names. Task `20261107-T131651Z-23216` removed Thing's legacy surface after this ruling.

## What this rule does not claim
- It does not itself rewrite every importer; I10 and domain migrations apply it when those surfaces are converted.
- It does not forbid keeping historical bytes readable; it forbids a second mint or a Thing-owned alias graph as the resolution API.
