---
Title: "Harf - Character Codec"
Labels: Draft
Start Date: 2023-07-06
ID: 469056
---
# Harf - Character Codec

## Abstract
**Harf** is a character encoding designed around a uniform 1-bit-per-byte framing model (`0` for the leading byte, `1` for continuation bytes) and a script-indexed multi-byte layout. It aims to minimize bit overhead for non-Latin scripts and provide a trivial bridge between 4-byte fixed-width storage and variable-width compressed streams via an omissible padding byte (`0x80`).

## Encoding Specification

### Bit Layout
Every Harf character consists of one **leading byte** whose most significant bit (MSB) is `0`, followed by zero or more **continuation bytes** whose MSB is `1`:

- **Leading byte (`Byte 1`)**: `0xxxxxxx` (`0x00`..`0x7F`, 7 payload bits, 128 values).
- **Continuation bytes (`Byte 2..N`)**: `1xxxxxxx` (`0x81`..`0xFF`, 127 payload values).
- **Padding byte**: `10000000` (`0x80`, decimal `128`). Reserved exclusively for fixed-width padding and **forbidden** as a payload continuation byte so that stripping `0x80` never creates ambiguity between 2-, 3-, and 4-byte sequences.

| Effective bytes | Byte 1 | Byte 2 | Byte 3 | Byte 4 | Payload capacity |
| :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `0xxxxxxx` | `10000000` | `10000000` | `10000000` | 128 |
| 2 | `0sssssss` | `1xxxxxxx` | `10000000` | `10000000` | 16,256 (128 × 127) |
| 3 | `0sssssss` | `1sssssss` | `1xxxxxxx` | `10000000` | 2,064,512 (128 × 127²) |
| 4 | `0sssssss` | `1sssssss` | `1sssssss` | `1xxxxxxx` | 262,193,024 (128 × 127³) |

- **1 effective byte**: Encodes the 128 single-byte characters (aligned with ASCII `0x00`..`0x7F`).
- **2 effective bytes**: `Byte 1` identifies a script (`0sssssss`); `Byte 2` (`0x81`..`0xFF`) identifies a character within that script.
- **3 effective bytes**: `Byte 1` and `Byte 2` identify an extended script; `Byte 3` identifies the character.
- **4 effective bytes**: `Byte 1..3` identify a deep script space; `Byte 4` identifies the character.

Although the framing rule extends to arbitrary length `N`, 4 effective bytes already address over 262 million characters (more than 235× the entire Unicode codespace of 1,114,112 code points).

### Fixed-Width vs. Compressed Representation
- **Uncompressed (fixed-width)**: Every character occupies 4 bytes, right-padded with `0x80`. This provides O(1) indexed access (like UTF-32) with simple bitwise decoding.
- **Compressed (variable-width)**: All `0x80` padding bytes are omitted, reducing each character to its effective byte length (1–4 bytes). Because `0x80` is forbidden in payload continuation positions, converting between fixed-width and compressed form is a stateless byte filter/pad operation.

## Critical Comparison with ASCII and UTF-8

### Summary Comparison

| Property | ASCII | UTF-8 | Harf (current design) |
| :--- | :--- | :--- | :--- |
| **1-byte capacity** | 128 | 128 | 128 |
| **2-byte capacity** | N/A | 1,920 (11 bits) | 16,256 (128 × 127) |
| **3-byte capacity** | N/A | 61,440 (16 bits) | 2,064,512 (128 × 127²) |
| **4-byte capacity** | N/A | 1,048,576 (21 bits) | 262,193,024 (128 × 127³) |
| **Prefix-free (no lookahead)** | Yes | Yes | **No** (needs 1-byte lookahead or EOF) |
| **Self-synchronizing** | Yes | Yes | Yes (scan back ≤ 3 bytes for MSB `0`) |
| **ASCII byte exclusivity** | Yes | Yes | **No** (`0x00..0x7F` starts multi-byte chars) |
| **NUL-terminated C-string safe** | Yes | Yes | **No** (`0x00` can start a multi-byte char) |
| **Byte-wise substring search safe** | Yes | Yes | **No** (1-byte char is prefix of 2-byte chars) |
| **Preserves code-point sort order** | Yes | Yes | **No** (2-byte chars interleave between ASCII bytes) |
| **Truncated stream detection** | N/A | Always invalid | **Silent misdecode** (becomes shorter valid char) |

### Where Harf's Critiques of ASCII and UTF-8 Hold
1. **UTF-8's framing tax penalizes non-Latin scripts**: UTF-8 spends a unary length prefix in the leading byte (`110`, `1110`, `11110`) plus 2 bits (`10`) on every continuation byte. Consequently, 2-byte UTF-8 holds only 1,920 non-ASCII code points, pushing Devanagari, Thai, Georgian, CJK, and many common symbols to 3 bytes, and Emoji/supplementary planes to 4 bytes. Harf's 1-bit-per-byte framing fits 16,256 characters in 2 bytes and over 2 million in 3 bytes, cutting storage for 3-byte UTF-8 scripts by ~33% and 4-byte characters by ~25%.
2. **Simpler bit manipulation and unbounded extensibility**: Harf requires only MSB tests (`< 0x80` vs `>= 0x80`) and bit shifts, with no unary prefix decoding and no 4-byte/6-byte ceiling.
3. **Trivial fixed-width ↔ variable-width duality**: UTF-8 and UTF-32 require full bit-repacking to convert between variable-width transport and fixed-width random access. Harf's `0x80` padding allows direct pad/strip conversion.
4. **ASCII's obsolete control-code footprint**: ASCII dedicates 33 of its 128 single-byte slots (`0x00..0x1F`, `0x7F`) to 1960s teletype control codes, while high-frequency modern characters such as ZWNJ (نیم‌فاصله) cost 3 bytes in UTF-8.

### Where Harf Falls Short (Critical Trade-offs)
1. **Not a prefix code**: Because `Byte 1` (`0xxxxxxx`) does not declare sequence length, a streaming decoder cannot emit a character upon receiving `Byte 1`; it must inspect the next byte (or EOF) to know whether a continuation byte follows.
2. **Silent corruption on truncation**: If a compressed Harf stream is truncated mid-sequence, the remaining prefix is a valid shorter character (e.g., a 2-byte Persian character truncated after `Byte 1` silently decodes as an ASCII character). UTF-8 always rejects truncated sequences as invalid.
3. **No ASCII byte exclusivity**: Because multi-byte Harf characters begin with `0x00..0x7F`, raw ASCII byte scans (`\0`, `/`, `\n`, `"`, or substring searches for ASCII literals) produce false positives inside non-ASCII characters. A shorter sequence **does** appear as a prefix of longer sequences.
4. **Broken byte-wise lexicographical ordering**: Unsigned byte comparison (`memcmp`) interleaves multi-byte characters between adjacent ASCII characters (e.g., `0x41 0x81` sorts between `'A'` and `'B'`).

### Verdict: Can Harf Replace ASCII and UTF-8?
- **Not as a drop-in replacement for UTF-8 on the open web, POSIX, or C ecosystems.** UTF-8's killer properties are not just ASCII compatibility for single bytes, but *ASCII byte exclusivity*, *prefix-freeness*, and *truncation safety*—properties that are information-theoretically coupled to reserving `0x00..0x7F` exclusively for 1-byte ASCII.
- **Viable as an internal/domain codec inside Memar.** In length-prefixed, typed binary environments (such as Syllab wire frames or internal script-indexed text buffers) where NUL-termination and raw ASCII delimiter scanning do not apply, Harf's higher 2-byte/3-byte density for non-Latin scripts and trivial 4-byte fixed-width duality are genuine advantages.

## Character and Encoding Boundary
Per [Character](../character/character.md), a `Character` and a character encoding are separate concepts:
- A character and an octet are not numeric widths.
- Harf declares its own character capsule (`Harf_Char`) satisfying the `Character` abstraction in [`modules/computer/codec/character/protocol/character.kh`](../character/protocol/character.kh). It does not introduce a replacement abstraction for `Character`.

## Open Design Decisions
1. **Framing polarity vs. ASCII exclusivity**: Keep `0xxxxxxx` as the leading byte for maximum density in length-prefixed Memar contexts, or reserve `0x00..0x7F` exclusively for ASCII (which restores prefix-freeness and C/POSIX compatibility at the cost of UTF-8-like bit overhead).
2. **ASCII control codes**: Preserve strict 1-byte ASCII compatibility (`0x00..0x7F` unchanged) or reclaim obsolete teletype control codes for modern text controls (e.g., ZWNJ) in a Memar-native character map.

## References
- [ASCII](https://en.wikipedia.org/wiki/ASCII)
- [UTF-8](https://en.wikipedia.org/wiki/UTF-8)
- [Self-synchronizing code](https://en.wikipedia.org/wiki/Self-synchronizing_code)
