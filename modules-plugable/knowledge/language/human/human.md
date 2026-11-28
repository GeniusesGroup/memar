# Human Language

## Scope

This optional capability specializes the generic [`Language`](../../../../modules/knowledge/language/language.md) domain for languages used by people, including spoken, signed, and written human languages.

It owns human-language concerns such as locale association and the conditions under which a language is suitable for human-readable Text. A human language is still one `Language` identity; this module adds human-specific classification without minting a parallel language identity.

## Boundaries

- A sentence, label, or other text value is an expression in a human language, not the language itself.
- Writing, speech, signing, and a locale are related human-language concerns, but they are not interchangeable with one another or with a transmission medium.
- This module does not own Text values or their editing lifecycle; those remain in the Text domain.
- This module does not require all human languages to have the same writing system or to be written at all.

## Identity and implementation

Each human language uses the shared `Language_Identifier` owned by the core [Language](../../../../modules/knowledge/language/language.md) module. Human classification adds a family membership; it does not create a parallel identity. An authority-specific identifier such as a locale tag can be added when a human-language service needs it, while remaining distinct from the shared identity.

The human family may own human-specific errors, locale interpretation, writing-system concerns, and other human-facing classifications. The core identifier stays in Language so Text and other kernel modules can refer to a language without depending on this optional family.

## Model boundary

This extension currently contributes its conceptual boundary, not a second identity protocol. Its concrete family-specific contract should be added when a shared human-language responsibility such as locale interpretation or writing-system compatibility is modeled; the general Text-to-Language relation remains usable with the core identity alone.
