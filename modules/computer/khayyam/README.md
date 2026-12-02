# Khayyam (`/modules/computer/khayyam/`)
This directory holds the language guide and the Khayyam-specific source forms for expressing concepts. The meaning of a concept such as Type, Variable Type, Method, or Scope belongs to its owning domain module; Khayyam documents how source expresses that concept.

The language and the domains it expresses are separate concerns, not layers in an ownership hierarchy. A Khayyam document may refer to a domain contract when explaining a source form, while leaving the concept's definition with that domain.

## Membership criterion
A document belongs here when it specifies a Khayyam source form or a language-level relation among source forms. A compiler, linter, or runtime realization may add implementation behavior, but that behavior does not redefine the domain concept named by a source form. Documents enter at whatever [Status](../../../modules-plugable/knowledge/documentation/explanation/explanation.md#labels) they carry, including Draft, and are developed here in place.

What does **not** belong here:
- **Concept documents** — a concept's definition stays with its domain module, even when Khayyam is its first realization. Khayyam documents the corresponding syntax and points to that definition.
- **Unrelated module contracts** — a module's domain contract stays with that module. Khayyam includes only the language-level form needed to express or relate its concepts.

## Citation direction
The documents themselves are not listed here — the folder listing is the index. This file only states the folder's role and criterion, which do not change when documents are added.
