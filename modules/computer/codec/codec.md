---
Title: "Codec Category"
Labels: Draft
Start Date: 2026-12-09
---
# Codec Category

## Abstract
The **codec** category groups modules concerned with converting values between representations and back: core codec contracts, binary byte-order encoding, character and string encodings, structured wire formats such as Syllab, compression, minification, and media representations.

## Subject
- The core bidirectional value-to-form contract lives in the [Codec](codec/codec.md) module.
- Concrete encoding families and companion representations (such as binary, character, string, syllab, compress, minify, and picture, plus pluggable guest formats under `modules-plugable/computer/codec/`) stand beside it as peer modules in this category.
