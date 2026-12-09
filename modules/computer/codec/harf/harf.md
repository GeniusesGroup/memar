---
Title: "Harf - Character Codec"
Labels: Draft
Start Date: 2023-07-06
ID: 469056
---
# Harf - Character Codec

## Abstract
**Harf** is a character encoding built on a uniform 1-bit-per-byte framing rule (`0` for the leading byte of a character, `1` for every continuation byte) and a script-indexed multi-byte layout. It exists because existing encodings either impose a steep per-character bit tax on non-Latin scripts (`UTF-8`), require whole-document metadata or byte-order conventions (`UTF-16`/`UTF-32` with BOM), or rely on stateful mode switching (`ISO-2022`). Harf pairs a stateless, endianness-independent byte stream with a direct, stateless duality between 4-byte fixed-width storage and variable-width compressed streams via an omissible padding byte (`0x80`).

Harf makes a clean break from legacy `ASCII` alignment: its 1-byte space (`0x00..0x7F`) is dedicated to **Core Mathematics and Universal Structural Notation** (conceptual, script-neutral), all natural human scripts stand as equal peers in the 2-byte space, and the 3-byte script-ID space (4-byte characters) holds extended scripts, experimental scripts, and—only as an intentionally high-cost convenience wrapper—legacy `ASCII`.

## Encoding Specification

### Bit Layout and Framing Rule
Every Harf character is composed of one **leading byte** whose most significant bit (MSB) is `0`, followed by zero or more **continuation bytes** whose MSB is `1`:

- **Leading byte (`Byte 1`)**: `0xxxxxxx` (`0x00`..`0x7F`, 7 payload bits, 128 distinct values).
- **Continuation bytes (`Byte 2..N`)**: `1xxxxxxx` (`0x81`..`0xFF`, 127 distinct payload values per byte).
- **Padding byte**: `10000000` (`0x80`, decimal `128`). This value is reserved exclusively for fixed-width padding and is **forbidden** in every payload continuation position. Forbidding `0x80` as a payload continuation byte guarantees that omitting `0x80` anywhere in a stream never causes a 3- or 4-byte character to collide with a shorter 2- or 3-byte character.

| Effective bytes | Byte 1 | Byte 2 | Byte 3 | Byte 4 | Payload capacity | Role |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| 1 | `0xxxxxxx` | `10000000` | `10000000` | `10000000` | 128 | Core Mathematics & Universal Structural Notation |
| 2 | `0sssssss` | `1xxxxxxx` | `10000000` | `10000000` | 16,256 (128 × 127) | Peer natural scripts & primary symbol blocks |
| 3 | `0sssssss` | `1sssssss` | `1xxxxxxx` | `10000000` | 2,064,512 (128 × 127²) | Extended scripts, large ideographic sets, Emoji |
| 4 | `0sssssss` | `1sssssss` | `1sssssss` | `1xxxxxxx` | 262,193,024 (128 × 127³) | Deep script space, experimental scripts, legacy compatibility wrappers |

Although the framing rule scales to arbitrary length `N` without exhausting leading-byte prefix bits, 4 effective bytes already address 262,193,024 distinct characters—more than 235× the entire Unicode codespace (1,114,112 code points).

### Fixed-Width vs. Compressed Representation
Harf defines two isomorphic representations of the same character sequence:
- **Uncompressed (4-byte fixed-width)**: Every character occupies exactly 4 bytes, right-padded with `0x80`. This gives O(1) indexed access (analogous to `UTF-32`) without changing the bit layout of any payload byte.
- **Compressed (variable-width, 1–4 bytes)**: All `0x80` padding bytes are removed. Because `0x80` is illegal in payload continuation positions, converting between uncompressed and compressed forms is a stateless filter/pad operation with no bit-repacking, multiplication, or division.

## Script Space Architecture

### 1. The 1-Byte Space: Core Mathematics & Universal Structural Notation
The 128 single-byte slots (`0x00..0x7F`) are not an arbitrary cherry-picked grab-bag and are **not** `ASCII`. They are formally assigned to **Core Mathematics and Universal Structural Notation**—the primary conceptual language for transmitting exact meaning across all human languages.
- **Conceptual, script-neutral numerals**: Numbers in the 1-byte space carry pure mathematical identity without belonging to any human script, just as a musical note is one universal concept regardless of whether a locale names it `C`, `Do`, or `دو`.
- **Strict boundary with natural scripts**: Natural-script characters—such as Greek letters used as variables or script-specific digits (Latin `1`, Persian `۱`, Arabic-Indic `١`)—belong to their own natural scripts, not to the 1-byte mathematical space.
- **Universal structural controls**: Essential modern text controls (such as null, space, newline, page break, and ZWNJ / نیم‌فاصله) live here rather than wasting 33 slots on obsolete 1960s teletype control codes (`SOH`, `STX`, `DC1..DC4`, etc.).
- Extended mathematical blocks (advanced operators, arrows, tensors, etc.) occupy dedicated 2-byte script IDs.

### 2. The 2-Byte Space: Equal Peer Natural Scripts
Every natural human script—Latin (English, etc.), Persian, Arabic, Cyrillic, Greek, Hebrew, Devanagari, Thai, and others—stands as an equal peer in the 2-byte space (`Byte 1` = script ID, `Byte 2` = character within that script).
- **No privileged 1-byte bias for English/Latin**: English holds no intrinsic priority that justifies distorting the entire encoding to keep Latin at 1 byte. As AI agents (هوشواره‌ها) accelerate content generation across all human languages, treating all natural scripts as peers is the cleaner, longer-lived architecture.
- **Modular, downloadable script packages**: Support for each natural script is packaged as its own pluggable module rather than statically compiled into every binary. Software loads or downloads only the script modules it actually needs.

### 3. The 3-Byte Script-ID Space (4-Byte Characters): Experimental & Legacy Wrappers
The 4-byte tier (`Byte 1..3` = 3-byte script ID, `Byte 4` = character) provides over 2 million script IDs and serves two deliberate architectural roles in addition to deep script spaces:
- **Experimental scripts range**: A dedicated sub-range of 3-byte script IDs is reserved for experimental, domain-specific, or community-created scripts. Anyone may use this range without central registration, and each software component explicitly declares whether it supports a given experimental script.
- **Intentionally high-cost legacy `ASCII` wrapper**: If legacy `ASCII` bytes ever need to be carried verbatim inside Harf for convenience, `ASCII` is assigned a **3-byte script ID** (making every wrapped `ASCII` byte a **4-byte** Harf character), completely separate from Harf's native 2-byte `ScriptLatin`. Making legacy `ASCII` deliberately expensive (4 bytes per byte) discourages casual misuse and pushes authors toward Harf's native scripts and Core Mathematics.

### 4. Single Canonical Home Without Suppressing Script Identity
Every distinct character has **one and only one** valid Harf encoding (no overlong or duplicate encodings of the same character). At the same time, **distinct script-specific characters that share a mathematical value remain distinct characters**—for example, the conceptual mathematical numeral `1` (1-byte Core Mathematics), the Persian digit `۱` (2-byte `ScriptPersian`), and the Latin digit `1` (2-byte `ScriptLatin`) have distinct identities beyond mere font rendering. Single Canonical Home prevents accidental duplicate encodings of the *same* character without restricting the creation or preservation of script-specific characters.

## Why Harf Makes These Design Choices

### 1. Minimizing Per-Character Framing Overhead for Non-Latin Scripts
`UTF-8` encodes sequence length in unary inside the leading byte (`110xxxxx`, `1110xxxx`, `11110xxx`) and spends 2 bits (`10`) on every continuation byte. As a result, 2-byte `UTF-8` holds only 11 payload bits (1,920 non-ASCII code points), pushing Devanagari, Thai, Georgian, Bengali, Ethiopic, CJK ideographs, and core mathematical symbols (`≠`, `≤`, `≥`, `∈`, `∀`, `∃`, `→`, `∑`, `∫`, `∞`) to 3 bytes, and Emoji/supplementary planes to 4 bytes.

Harf spends exactly 1 bit per byte on framing (`0` = start, `1` = continuation). This increases 2-byte capacity to **16,256** characters (over 8× `UTF-8`'s 2-byte capacity) and 3-byte capacity to **2,064,512** characters (larger than all of Unicode). Core mathematical symbols shrink from 3 bytes in `UTF-8` to **1 byte** in Harf (~66% smaller), 3-byte `UTF-8` scripts shrink to **2 bytes** (~33% smaller), and 4-byte characters shrink to **3 bytes** (~25% smaller).

### 2. Stateless, BOM-Free, Endianness-Independent Character Decoding
Encodings such as `UTF-16` and `UTF-32` depend on byte order (big-endian vs. little-endian) and require out-of-band metadata or a Byte Order Mark (BOM) at the start of a document to be interpreted unambiguously. Stateful encodings such as `ISO-2022` require scanning from the start of a document to track active shift states.

Harf is strictly byte-oriented, endianness-independent, and stateless:
- No BOM or document-level header is needed to decode any character or segment.
- Leading bytes (`0xxxxxxx`) and continuation bytes (`1xxxxxxx`) are strictly disjoint, making Harf **self-synchronizing** in both compressed and uncompressed forms. From any arbitrary byte offset, backing up at most 3 bytes to the nearest byte with MSB `0` always lands on an exact character boundary.
- **Lookahead distinction**: In the uncompressed 4-byte form, every character ends at a fixed 4-byte boundary with zero lookahead. In the compressed variable-width form, because `Byte 1` does not declare the total length of the character, a streaming decoder requires **1-byte lookahead** (or end-of-frame) to confirm that the next byte starts a new character (`MSB = 0`) rather than continuing the current one (`MSB = 1`). This remains completely stateless and requires no document-level context, while differing from a 0-lookahead prefix code like `UTF-8`.

### 3. Layer Separation: Transport Integrity Does Not Belong in the Character Codec
A consequence of Harf's 1-bit framing is that **if a compressed Harf byte stream is truncated mid-character, the remaining prefix forms a valid shorter character**. `UTF-8` avoids this by paying extra unary length bits in every leading byte so that any truncated sequence is syntactically invalid.

Harf **deliberately refuses** to pay that permanent per-character bit tax for truncation detection:
- **Network and transport integrity belong to lower layers**: In Memar's layered architecture, reliable delivery, frame boundaries, and integrity verification are the sole responsibility of Layer 1 / transport framing and authenticated encryption—never duplicated across higher layers. Modern text is not transmitted as an unframed raw byte stream over an unreliable teletype wire. Paying extra bits on every character forever to re-detect wire truncation inside the character codec duplicates lower-layer guarantees at a permanent storage and bandwidth cost.
- **In-memory slicing safety belongs to typed boundaries and tests**: Preventing mid-character cuts during local text manipulation is enforced by operating on typed `Character` boundaries (never slicing arbitrary raw octets) and verifying string/codec operations with thorough tests, rather than bloating the wire encoding.

### 4. Direct Fixed-Width ↔ Variable-Width Duality
Converting between `UTF-8` (variable-width transport) and `UTF-32` (fixed-width random access) requires full bit extraction and repacking on every character. Harf's `0x80` padding allows a single character layout to serve both roles: uncompressed 4-byte arrays for O(1) indexed operations, and `0x80`-stripped byte sequences for compact storage and wire transport.

### 5. Deliberate Independence from Legacy `ASCII`
Because Harf's multi-byte leading byte already uses `0x00..0x7F`, Harf cannot provide C/POSIX byte-level `ASCII` exclusivity (NUL-terminated strings, raw byte `/` or `\n` splitting, or `memcmp` code-point sorting) regardless of what occupies the 1-byte table. Rather than compromising the encoding to preserve partial legacy illusions (such as raw English hex-dump readability or 1-byte privilege for English), Harf rejects legacy `ASCII` alignment outright and relies on explicit transcoding (`EncodeToUTF8` / `DecodeFromUTF8`) at external boundaries.

## Comparison with ASCII and UTF-8

| Property | ASCII | UTF-8 | Harf |
| :--- | :--- | :--- | :--- |
| **1-byte space** | English + 33 teletype controls (128) | Same as ASCII (128) | Core Mathematics & Universal Structural Notation (128) |
| **2-byte capacity** | N/A | 1,920 (11 bits) | 16,256 (128 × 127) — all natural scripts as peers |
| **3-byte capacity** | N/A | 61,440 (16 bits) | 2,064,512 (128 × 127²) |
| **4-byte capacity** | N/A | 1,048,576 (21 bits) | 262,193,024 (128 × 127³) — incl. experimental & legacy wrapper |
| **BOM / endianness needed** | No | No | No |
| **Stateless decoding** | Yes | Yes | Yes |
| **Self-synchronizing** | Yes | Yes | Yes (back up ≤ 3 bytes to MSB `0`) |
| **0-byte lookahead (prefix-free)** | Yes | Yes | Uncompressed: Yes; Compressed: No (1-byte lookahead or end-of-frame) |
| **Detects mid-char wire truncation** | N/A | Yes (via unary length prefix) | No (delegated to transport/framing layer) |
| **ASCII byte exclusivity (`0x00..0x7F`)** | Yes | Yes | No (deliberately independent of legacy C/POSIX byte scanning) |
| **Preserves code-point `memcmp` order** | Yes | Yes | No (multi-byte chars interleave between 1-byte chars) |

## Character and Encoding Boundary
Per [Character](../character/character.md), a `Character` and a character encoding are distinct concepts:
- A character and an octet are not numeric widths.
- Harf declares its own character contract (`Harf_Char`) satisfying the `Character` abstraction in [`modules/computer/codec/character/protocol/character.kh`](../character/protocol/character.kh). It does not redefine or replace `Character`.
- Protocol contracts live in `protocol/` (`harf-char.kh`, `harf-script.kh`, `harf-codec.kh`) and error contracts live in `errors/`.
- Conversion to and from external encodings (`UTF-8`, `ASCII`) happens explicitly at system boundaries, never by silently treating raw octets as Harf characters.

## References
- [ASCII](https://en.wikipedia.org/wiki/ASCII)
- [UTF-8](https://en.wikipedia.org/wiki/UTF-8)
- [Self-synchronizing code](https://en.wikipedia.org/wiki/Self-synchronizing_code)
