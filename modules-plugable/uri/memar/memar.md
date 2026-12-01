---
Title: "Memar URN namespace"
Labels: Draft
---
# Memar URN namespace

## Abstract
This pluggable module owns Memar's shared URN namespace identifier and the refusal used when a URN's NID is not that word. Subject spellings (Identifier, and later peers) live in sibling modules under `uri/` that import this NID.

## Introduction
### Motivation
The NID word is one organization choice shared by every Memar URN form. Keeping it here prevents each subject module from redeclaring it.

## Explanation
### What this module holds
- [`Memar_NID`](primitive/nid.kh) — the namespace word.
- [`Memar_URN_Error_WrongNID`](errors/wrong_nid.kh) — shared refusal for a non-Memar NID.

It offers no subject build/parse services. Standard MediaType syntax and parsing are owned by the [Media Type module](../media-type/media-type.md); URI-to-Identifier associations belong to [identifier-uri](../identifier-uri/identifier-uri.md).

### Subject modules
A Memar URN subject module under `uri/` imports `Memar_NID`, uses net/uri `URN`, and owns its own NSS head and services. Example: [`memar-identifier`](../memar-identifier/memar-identifier.md).

## Changelog
- Thinned to shared NID after Identifier spelling moved to `uri/memar-identifier` (task `20261118-T122605Z-13576`).
