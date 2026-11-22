---
Title: "Memar URN Rule — Subject modules import Memar_NID"
Labels: Draft
---
# Memar URN Rule — Subject modules import Memar_NID

## The rule
- **A Memar URN subject module under `modules-plugable/uri/` imports [`Memar_NID`](../../primitive/nid.kh) and does not declare its own NID word.**
- **When a URN's NID is not Memar's, the service refuses with [`Memar_URN_Error_WrongNID`](../../errors/wrong_nid.kh)** (or propagates it), and does not invent a second wrong-NID error.

## Why it exists
The NID is one shared organization choice. Redeclaring it in each subject module creates drift and a second owner.

## What this rule does not claim
- It does not name which NSS heads exist; each subject module owns its head.
- It does not require Media Type to use URN.
