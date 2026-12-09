---
Title: "Harf - Character Codec"
Labels: Draft
Start Date: 2023-07-06
ID: 469056
---
# Harf - Character Codec

## Abstract
**Harf** is a character encoding built on a uniform 1-bit-per-byte framing rule (`0` for the leading byte of a character, `1` for every continuation byte) and a script-indexed multi-byte layout. It exists because existing encodings either impose a steep per-character bit tax on non-Latin scripts (`UTF-8`), require whole-document metadata or byte-order conventions (`UTF-16`/`UTF-32` with BOM), or rely on stateful mode switching (`ISO-2022`). Harf pairs a stateless, endianness-independent byte stream with a direct, stateless duality between 4-byte fixed-width storage and variable-width compressed streams via an omissible padding byte (`0x80`).

## Encoding Specification

### Bit Layout and Framing Rule
Every Harf character is composed of one **leading byte** whose most significant bit (MSB) is `0`, followed by zero or more **continuation bytes** whose MSB is `1`:

- **Leading byte (`Byte 1`)**: `0xxxxxxx` (`0x00`..`0x7F`, 7 payload bits, 128 distinct values).
- **Continuation bytes (`Byte 2..N`)**: `1xxxxxxx` (`0x81`..`0xFF`, 127 distinct payload values per byte).
- **Padding byte**: `10000000` (`0x80`, decimal `128`). This value is reserved exclusively for fixed-width padding and is **forbidden** in every payload continuation position. Forbidding `0x80` as a payload continuation byte guarantees that omitting `0x80` anywhere in a stream never causes a 3- or 4-byte character to collide with a shorter 2- or 3-byte character.

| Effective bytes | Byte 1 | Byte 2 | Byte 3 | Byte 4 | Payload capacity |
| :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `0xxxxxxx` | `10000000` | `10000000` | `10000000` | 128 |
| 2 | `0sssssss` | `1xxxxxxx` | `10000000` | `10000000` | 16,256 (128 × 127) |
| 3 | `0sssssss` | `1sssssss` | `1xxxxxxx` | `10000000` | 2,064,512 (128 × 127²) |
| 4 | `0sssssss` | `1sssssss` | `1sssssss` | `1xxxxxxx` | 262,193,024 (128 × 127³) |

- **1 effective byte**: Encodes the 128 single-byte characters.
- **2 effective bytes**: `Byte 1` (`0sssssss`) identifies a script; `Byte 2` (`0x81`..`0xFF`) identifies one of 127 characters within that script.
- **3 effective bytes**: `Byte 1` and `Byte 2` identify an extended script block (16,256 blocks); `Byte 3` identifies the character within that block.
- **4 effective bytes**: `Byte 1..3` identify a deep script space (2,064,512 blocks); `Byte 4` identifies the character.

Although the framing rule scales to arbitrary length `N` without exhausting leading-byte prefix bits, 4 effective bytes already address 262,193,024 distinct characters—more than 235× the entire Unicode codespace (1,114,112 code points).

### Fixed-Width vs. Compressed Representation
Harf defines two isomorphic representations of the same character sequence:
- **Uncompressed (4-byte fixed-width)**: Every character occupies exactly 4 bytes, right-padded with `0x80`. This gives O(1) indexed access (analogous to `UTF-32`) without changing the bit layout of any payload byte.
- **Compressed (variable-width, 1–4 bytes)**: All `0x80` padding bytes are removed. Because `0x80` is illegal in payload continuation positions, converting between uncompressed and compressed forms is a stateless filter/pad operation with no bit-repacking, multiplication, or division.

## Why Harf Makes These Design Choices

### 1. Minimizing Per-Character Framing Overhead for Non-Latin Scripts
`UTF-8` encodes sequence length in unary inside the leading byte (`110xxxxx`, `1110xxxx`, `11110xxx`) and spends 2 bits (`10`) on every continuation byte. As a result, 2-byte `UTF-8` holds only 11 payload bits (1,920 non-ASCII code points). Living scripts such as Devanagari, Thai, Georgian, Bengali, Ethiopic, CJK ideographs, and many mathematical/typographic symbols are pushed to 3 bytes, and Emoji/supplementary planes require 4 bytes.

Harf spends exactly 1 bit per byte on framing (`0` = start, `1` = continuation). This increases 2-byte capacity to **16,256** characters (over 8× `UTF-8`'s 2-byte capacity) and 3-byte capacity to **2,064,512** characters (larger than all of Unicode). Most scripts that pay 3 bytes in `UTF-8` fit in 2 bytes in Harf (~33% smaller), and characters that pay 4 bytes in `UTF-8` fit in 3 bytes (~25% smaller).

### 2. Stateless, BOM-Free, Endianness-Independent Character Decoding
Encodings such as `UTF-16` and `UTF-32` depend on byte order (big-endian vs. little-endian) and require out-of-band metadata or a Byte Order Mark (BOM) at the start of a document to be interpreted unambiguously. Stateful encodings such as `ISO-2022` require scanning from the beginning of a document to track active shift states.

Harf is strictly byte-oriented, endianness-independent, and stateless:
- No BOM or document-level header is needed to decode any character or segment.
- Leading bytes (`0xxxxxxx`) and continuation bytes (`1xxxxxxx`) are strictly disjoint, making Harf **self-synchronizing** in both compressed and uncompressed forms. From any arbitrary byte offset, backing up at most 3 bytes to the nearest byte with MSB `0` always lands on an exact character boundary.
- **Lookahead distinction**: In the uncompressed 4-byte form, every character ends at a fixed 4-byte boundary with zero lookahead. In the compressed variable-width form, because `Byte 1` does not declare the total length of the character, a streaming decoder requires **1-byte lookahead** (or end-of-frame) to confirm that the next byte starts a new character (`MSB = 0`) rather than continuing the current one (`MSB = 1`). This is still completely stateless and requires no document-level context, but it is distinct from a strict 0-lookahead prefix code like `UTF-8`.

### 3. Layer Separation: Transport Integrity Does Not Belong in the Character Codec
A major consequence of Harf's 1-bit framing is that **if a compressed Harf byte stream is truncated mid-character, the remaining prefix forms a valid shorter character** (for example, a 2-byte character truncated after `Byte 1` decodes as a 1-byte character). `UTF-8` avoids this by paying extra unary length bits in every leading byte so that any truncated sequence is syntactically invalid.

Harf **deliberately refuses** to pay that permanent per-character bit tax for truncation detection:
- **Network and transport integrity belong to lower layers**: In Memar's layered architecture, reliable delivery, frame boundaries, and integrity verification are the sole responsibility of Layer 1 / transport framing and authenticated encryption—never duplicated across higher layers. Modern text is not transmitted as an unframed raw byte stream over an unreliable teletype wire. Paying extra bits on every character forever to re-detect wire truncation inside the character codec duplicates lower-layer guarantees at a permanent storage and bandwidth cost.
- **In-memory slicing safety belongs to typed boundaries and tests**: Preventing mid-character cuts during local text manipulation is enforced by operating on `Character` boundaries (never slicing arbitrary raw octets) and verifying string/codec operations with thorough tests, rather than bloating the wire encoding.

### 4. Direct Fixed-Width ↔ Variable-Width Duality
Converting between `UTF-8` (variable-width transport) and `UTF-32` (fixed-width random access) requires full bit extraction and repacking on every character. Harf's `0x80` padding allows a single character layout to serve both roles: uncompressed 4-byte arrays for O(1) indexed operations, and `0x80`-stripped byte sequences for compact storage and wire transport.

## Comparison with ASCII and UTF-8

| Property | ASCII | UTF-8 | Harf |
| :--- | :--- | :--- | :--- |
| **1-byte capacity** | 128 | 128 | 128 |
| **2-byte capacity** | N/A | 1,920 (11 bits) | 16,256 (128 × 127) |
| **3-byte capacity** | N/A | 61,440 (16 bits) | 2,064,512 (128 × 127²) |
| **4-byte capacity** | N/A | 1,048,576 (21 bits) | 262,193,024 (128 × 127³) |
| **BOM / endianness needed** | No | No | No |
| **Stateless decoding** | Yes | Yes | Yes |
| **Self-synchronizing** | Yes | Yes | Yes (back up ≤ 3 bytes to MSB `0`) |
| **0-byte lookahead (prefix-free)** | Yes | Yes | Uncompressed: Yes; Compressed: No (1-byte lookahead or end-of-frame) |
| **Detects mid-char wire truncation** | N/A | Yes (via unary length prefix) | No (delegated to transport/framing layer) |
| **ASCII byte exclusivity (`0x00..0x7F`)** | Yes | Yes | No (`0x00..0x7F` also starts multi-byte characters) |
| **NUL-terminated C-string safe** | Yes | Yes | No (`0x00` can start a multi-byte character) |
| **Raw byte substring search safe** | Yes | Yes | No (1-byte char can match Byte 1 of a multi-byte char) |
| **Preserves code-point `memcmp` order** | Yes | Yes | No (multi-byte chars interleave between 1-byte chars) |

### Role Relative to UTF-8
Harf is **not** a drop-in replacement for `UTF-8` in C/POSIX or open-web byte-scanning ecosystems, because `UTF-8`'s compatibility with legacy tools depends on *ASCII byte exclusivity* (bytes `0x00..0x7F` never appear inside multi-byte characters, so NUL-termination, raw `/` or `\n` splitting, and `memcmp` sorting work without decoding). That exclusivity is information-theoretically coupled to spending extra framing bits on non-ASCII characters.

Inside Memar—where strings are length-prefixed rather than NUL-terminated, transport integrity is guaranteed by lower layers, text operations work on typed `Character` boundaries, and external boundaries explicitly transcode to/from `UTF-8`—Harf trades away legacy C-string compatibility in exchange for significantly higher density across non-Latin scripts, simpler bitwise mechanics, and lossless 4-byte fixed-width ↔ compressed duality.

## Evaluated Alternatives for the 1-Byte Space (`0x00..0x7F`)
Because Harf's multi-byte leading byte already uses `0x00..0x7F`, Harf **cannot** offer C/POSIX byte-level ASCII exclusivity regardless of what is placed in the 128 single-byte slots. Therefore, choosing what occupies the 1-byte table is a deliberate design choice among three alternatives:

1. **Alternative A — Strict ASCII alignment (`0x00..0x7F` unchanged)**:
   - *Pros*: Zero-cost pass-through for pure ASCII text (English prose, source code, JSON, URLs); single-byte English text remains directly readable in raw hex dumps and logs.
   - *Cons*: Wastes 33 of the 128 precious 1-byte slots (`0x00..0x1F` and `0x7F`) on obsolete 1960s teletype control codes (SOH, STX, DC1..DC4, etc.), while modern high-frequency characters such as ZWNJ (نیم‌فاصله) remain multi-byte; risks misleading readers into assuming C/POSIX ASCII byte-scanning compatibility that does not exist.
2. **Alternative B — Printable ASCII preserved, obsolete controls reclaimed (`0x20..0x7E` kept as ASCII; `0x00..0x1F` and `0x7F` reclaimed)**:
   - *Pros*: Keeps English text, source code, digits, and common punctuation at 1 byte and human-readable in hex dumps, while reclaiming ~28–30 obsolete teletype slots for modern structural/text characters (e.g., ZWNJ, modern line/page separators, universal symbols). Explicitly signals that Harf is a distinct encoding rather than legacy ASCII.
   - *Cons*: Still privileges Latin/English letters over other scripts in 1-byte density, and still requires explicit transcoding at external ASCII/UTF-8 boundaries.
3. **Alternative C — Full clean-slate (no ASCII alignment at all)**:
   - *Pros*: Complete break from legacy encoding baggage; allows a fully script-neutral 1-byte table (for example, universal digits, punctuation, whitespace, and modern text controls shared equally across all languages, placing Latin alongside Persian, Arabic, Cyrillic, etc. as peer 2-byte scripts) with zero implicit assumptions of ASCII compatibility.
   - *Cons*: Pure English prose and ASCII-heavy programming syntax/protocols double in size (2 bytes/character instead of 1) if Latin moves to 2 bytes; raw hex dumps are unreadable without a Harf decoder; every external boundary requires a full table lookup rather than a fast path for ASCII.

*(Status: Open decision — the choice among Alternatives A, B, and C governs the final character table and `Harf_Char` mapping.)*

## Character and Encoding Boundary
Per [Character](../character/character.md), a `Character` and a character encoding are distinct concepts:
- A character and an octet are not numeric widths.
- Harf declares its own character capsule (`Harf_Char`) satisfying the `Character` abstraction in [`modules/computer/codec/character/protocol/character.kh`](../character/protocol/character.kh). It does not redefine or replace `Character`.
- Conversion to and from external encodings (`UTF-8`, `ASCII`) happens explicitly at system boundaries, never by silently treating raw octets as Harf characters.

## References
- [ASCII](https://en.wikipedia.org/wiki/ASCII)
- [UTF-8](https://en.wikipedia.org/wiki/UTF-8)
- [Self-synchronizing code](https://en.wikipedia.org/wiki/Self-synchronizing_code)
