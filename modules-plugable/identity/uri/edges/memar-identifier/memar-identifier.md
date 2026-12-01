---
Title: "Memar Identifier URN"
Labels: Draft
---
# Memar Identifier URN

## Abstract
This module spells a retained [Identifier](../../../../../modules/identity/identifier/identifier.md) as a URN under Memar's NID and reads that spelling back. It imports [`Memar_NID`](../memar/primitive/nid.kh) and the RFC [`URN`](../../../../net/uri/protocol/urn.kh) types; it declares neither again.

## Introduction
### Motivation
Identifier needs a location-independent cite form. That form is one URI-protocol subject, closed here—not an open hub for every Memar URN use.

## Explanation
### Services
- [`Identifier_URN_Build`](services/build-urn/protocol/build-urn.kh) — Identifier in, `URN` out.
- [`Identifier_URN_Parse`](services/parse-urn/protocol/parse-urn.kh) — `URN` in, Identifier out.

NSS head is the primitive [`Identifier_URN_NSS_Head`](primitive/nss-head.kh). NID is imported from [`Memar_NID`](../memar/primitive/nid.kh) under [`Subject modules import Memar_NID`](../memar/rules/subject-modules-import-nid/subject-modules-import-nid.md). NID mismatches use [`Memar_URN_Error_WrongNID`](../memar/errors/wrong_nid.kh).

### Closure
Further Memar URN subjects are sibling modules under `uri/`, not additions to this module.

## Changelog
- Module opened by split from `uri/memar` (task `20261118-T122605Z-13576`).
