---
Title: "Media Type"
Labels: Draft
---
# Media Type

## Meaning
A media type is a structured text value that labels the format of a representation. `application/json` is one such value. This module owns the media-type syntax, its parsed components, and refusal of invalid spellings. It models the value as a URI spelling; it does not decide which object, if any, that spelling identifies.

## Syntax and parsing
`Parse_MediaType` parses one media type using [RFC 9110 sections 8.3.1 and 5.6.6](https://www.rfc-editor.org/rfc/rfc9110.html#section-8.3.1). A media type consists of a top-level type, a subtype, and optional parameters. Type and subtype are case-insensitive; the parser emits their base spelling in lower case. It preserves the complete subtype and parameter text. A tree prefix and a structured-syntax suffix are conventions within the subtype, not separate parts of this model.

`MediaType_Parsed` exposes `MainType`, `SubType`, `Parameters`, and `BaseMediaType`. `BaseMediaType` is the normalized type/subtype spelling without parameters. Parameters describe one representation or its processing; they do not change the base spelling. Their interpretation belongs to the protocol or format that defines them. Invalid syntax produces `MediaType_Error_InvalidSpelling`.

## Boundary
`MediaType` is the media-type value contract and composes `String`. The parser accepts it through `Observer_MediaType` and returns normalized components and a parameter-free value. A media type's own `Type_Identifier`, any alias that resolves to it, and the meaning a consumer gives the representation are responsibilities outside this parser. This module has no identity mint, alias table, lookup index, or persistence store.
