---
Title: "Media Type"
Labels: Draft
---
# Media Type

## Meaning
A media type is a structured text value that labels the format of a representation. `application/json` is one such value. This module owns the media-type syntax, its parsed components, and refusal of invalid spellings. The spelling is a textual name by which its `Type_Identifier` may be found; parsing does not resolve or mint that identity.

## Syntax and parsing
`Parse_MediaType` parses one media type using [RFC 9110 sections 8.3.1 and 5.6.6](https://www.rfc-editor.org/rfc/rfc9110.html#section-8.3.1). A media type consists of a top-level type, a subtype, and optional parameters. Type and subtype are case-insensitive; the parser emits their base spelling in lower case. It preserves the complete subtype and parameter text. A tree prefix and a structured-syntax suffix are conventions within the subtype, not separate parts of this model.

`MediaType_Parsed` exposes `MainType`, `SubType`, `Parameters`, and `BaseMediaType`. `BaseMediaType` is the normalized type/subtype spelling without parameters. Parameters describe one representation or its processing; they do not change the base spelling. Their interpretation belongs to the protocol or format that defines them. Invalid syntax produces `MediaType_Error_InvalidSpelling`.

## Boundary
`MediaType` is the media-type value contract and composes `String`. The parser accepts it through `Observer_MediaType` and returns normalized components and a parameter-free value. `Type_Identifier` remains the identity; association and lookup of a spelling are handled by the [generic identity URI module](../../uri.md). This parser has no identity mint, alias table, lookup index, or persistence store.
