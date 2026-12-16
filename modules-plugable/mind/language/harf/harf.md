---
Title: "Harf - Character Codec"
Labels: Draft
Start Date: 2023-07-06
ID: 469056
---
# Harf - Character Codec

## Abstract
**Harf** is a 1-to-4-octet character encoding built on a uniform 1-bit-per-octet VLQ framing rule (`1` for prefix/script-ID octets, `0` for the final character octet) with `0x80` reserved exclusively for trailing 4-octet fixed-width padding. It provides stateless, endianness-independent, BOM-free, 0-lookahead prefix-free decoding and a direct duality between 4-octet fixed-width storage and variable-width compressed streams.

Harf makes a clean break from legacy `ASCII` alignment: its 1-octet space (`0x00..0x7F`) is formally assigned to **Core Mathematics and Universal Structural Notation** (conceptual, script-neutral), each natural language or semantic symbol system receives at most **one** curated 2-octet script ID (with overflow continuing in the 3-octet tier), and the 3-octet script-ID space (4-octet characters) holds deep scripts, experimental scripts, and—only as an intentionally costly convenience wrapper—legacy `ASCII`.

This kernel module (`modules/computer/codec/harf/`) owns **only** the Harf framing model, protocol contracts, and error contracts; it knows nothing of any specific language's characters. Languages, their signs (`Sign`), and their pluggable language packs (`Language_Pack`) are owned by [Language](../../../mind/language/language.md) and live under `modules-plugable/mind/language/` (bridged to character encodings through `written-form/Sign_Written_Form`). Harf does not create a duplicate hierarchy of language modules—only non-Memar legacy codec wrappers (such as `ascii-legacy`) remain under `modules-plugable/computer/codec/harf/`.

## Encoding Specification

### Bit Layout and Framing Rule (`1* 0` VLQ + `0x80` Padding)
Every Harf character consists of zero to three **prefix (script-ID) octets** whose most significant bit (MSB) is `1`, terminated by exactly one **final (character) octet** whose MSB is `0`:

- **Prefix / Script-ID octets (`Byte 1..k-1`)**: `1sssssss` (`0x81`..`0xFF`, 127 distinct values per octet).
- **Final / Character octet (`Byte k`)**: `0xxxxxxx` (`0x00`..`0x7F`, 7 payload bits, 128 distinct values).
- **Padding octet**: `10000000` (`0x80`, decimal `128`). Reserved exclusively for trailing fixed-width padding and **forbidden** in every prefix position and in compressed streams.
- **Why `0x80` (`10000000`) and not `0x00` (`00000000`)**: The MSB classifies octets by **semantic role**, not left-vs-right position: `MSB = 0` (`0x00..0x7F`, 128 values) is the **sole character terminator** ("emit"), while `MSB = 1` (`0x80..0xFF`, 128 values) is a **non-terminating structural octet** (non-zero `0x81..0xFF` = active prefix; zero payload `0x80` = empty trailing pad, matching `INT8_MIN = -128` in signed 8-bit arithmetic). Consequently, **every character has exactly one `MSB = 0` octet in both compressed and uncompressed forms** (enabling 2-instruction SIMD `popcnt(~PMOVMSKB)` character counting on either form). Using `0x00` instead would either destroy stateless `strip(pad)` compression (deleting `0x00` characters and letting uncompressed buffers pass `ValidateCompressed` as ghost NULLs) or—if `0x00` were forbidden in payloads—shrink every language pack to 127 slots, break the verbatim 128-byte legacy `ASCII` wrapper and 7-bit hardware keyboard pass-through, and break the single-`MSB = 0`-per-character invariant.
- **Hard 4-octet ceiling**: Valid Harf characters have length \(1 \le k \le 4\). Enforcing a hard 4-octet ceiling guarantees exact isomorphism with the 4-octet uncompressed representation and guarantees bounded \(\le 3\)-octet boundary synchronization.

| Effective octets | Byte 1 | Byte 2 | Byte 3 | Byte 4 | Payload capacity | Role |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| 1 | `0xxxxxxx` | `10000000` | `10000000` | `10000000` | 128 | Core Mathematics & Universal Structural Notation |
| 2 | `1sssssss` | `0xxxxxxx` | `10000000` | `10000000` | 16,256 (127 × 128) | Curated 1-ID-per-language core scripts & Extended Math |
| 3 | `1sssssss` | `1sssssss` | `0xxxxxxx` | `10000000` | 2,064,512 (127² × 128) | Extended/overflow characters, large ideographic sets, semantic symbol languages |
| 4 | `1sssssss` | `1sssssss` | `1sssssss` | `0xxxxxxx` | 262,193,024 (127³ × 128) | Deep script space, experimental scripts, legacy compatibility wrappers |

4 effective octets address 262,193,024 distinct characters—more than 235× the entire Unicode codespace (1,114,112 code points).

### Fixed-Width vs. Compressed Representation
Harf defines two isomorphic representations of the same character sequence:
- **Uncompressed (4-octet fixed-width)**: Every character occupies exactly 4 octets, right-padded with `0x80` after the terminating `0xxxxxxx` octet. This provides O(1) character-slot indexing (analogous to `UTF-32`) without altering any payload octet.
- **Compressed (variable-width, 1–4 octets)**: All trailing `0x80` padding octets are omitted. Because `0x80` is illegal in prefix positions and `0xxxxxxx` terminates every character, stripping `0x80` from valid uncompressed data is a stateless byte filter.

## Script Space Architecture

### 1. The 1-Octet Space: Core Mathematics & Universal Structural Notation
The 128 single-octet slots (`0x00..0x7F`) are formally assigned to **Core Mathematics and Universal Structural Notation**—the universal conceptual language for transmitting exact meaning across all human languages.
- **Conceptual, script-neutral numerals**: Numbers in the 1-octet space carry pure mathematical identity without belonging to any human script, just as a musical note is one universal concept regardless of whether a locale names it `C`, `Do`, or `دو`.
- **Strict boundary with natural scripts**: Natural-script characters—such as Greek letters or script-specific digits (`۱`, `١`, `1`)—belong to their own natural language modules, never to Core Mathematics.
- **Universal structural controls**: Modern structural controls (such as null, space, newline, page break, ZWNJ / نیم‌فاصله, ZWJ, and BiDi isolate controls) live here rather than wasting 33 slots on obsolete 1960s teletype codes.
- **Extended Mathematics**: Mathematics receives one dedicated 2-octet ID (128 additional slots, 256 core+extended math slots total), with specialized mathematical notation continuing in the 3-octet tier.

### 2. The 2-Octet Space: Strict One-ID Discipline per Language
The 2-octet tier provides 127 script IDs (`0x81..0xFF`), each holding **128** carefully curated core characters (`0x00..0x7F`).
- **At most one 2-octet ID per language**: No natural language is allowed to consume multiple 2-octet IDs. This forces disciplined curation—each language pack includes only characters genuinely belonging to that language (for example, Persian includes `ی` and `ک` without dumping Arabic-only `ي` or `ك` into Persian). Any overflow or rare characters of a language continue in the **3-octet tier**.
- **Why Harf's clean-slate discipline eliminates historical encoding bloat**: Legacy encodings like Unicode appear to require thousands of code points per script because of historical compromises that Harf refuses to inherit:
  1. *Pre-OpenType presentation forms*: Unicode's Arabic block alone carries ~794 duplicated contextual glyph forms (isolated, initial, medial, final) and pre-baked ligatures inherited solely for backward compatibility with 1980s code pages. Modern shaping engines need only the single logical character.
  2. *Multi-language unions*: Unicode merged dozens of distinct languages (Arabic, Persian, Urdu, Pashto, Kurdish, Sindhi, Uyghur, etc.) into one sprawling script block, and merged hundreds of precomposed Latin/diacritic combinations into Latin.
  When stripped of presentation-form duplicates and scoped cleanly to one authentic language, nearly every living phonetic language requires only ~60–95 characters—fitting comfortably inside 128 slots with ~35–50 slots of headroom to spare. Logographic/syllabic systems (Han, Hangul, Ethiopic) continue cleanly in the 3-octet tier.
- **Direct hardware-keyboard alignment**: Physical keyboards (ANSI 104, ISO 105, JIS 109) rarely exceed 128 keys; larger symbol sets are already partitioned into separate keyboard layers or virtual keyboards. Under Harf's `1* 0` framing, a hardware or virtual keyboard emits a language-agnostic 7-bit character code (`0x00..0x7F`), and the active input language simply prepends its `1sssssss` prefix octet to form a valid 2-octet Harf character (`[1sssssss, 0xxxxxxx]`) without a lookup table.
- **No 1-octet privilege for English/Latin**: All natural human languages stand as equal peers in the 2-octet tier. As AI agents (هوشواره‌ها) accelerate multilingual content creation, treating all languages as peers avoids distorting the encoding around English.
- **Primary 2-octet semantic symbol languages (instead of monolithic Emoji)**: Modern digital communication—and Memar's own [`reaction`](../../../../modules-plugable/knowledge/reaction/reaction.md) domain—uses expressive and evaluative symbols at higher frequency than many natural scripts. Rather than Unicode's sprawling, 4-to-15-byte Emoji/ZWJ dump, Harf elevates structured, scientifically grounded semantic symbol languages to **primary 2-octet languages** (e.g., *Emotion & Expression* `0x85`, *Body Language & Gestures* `0x86`, and *Evaluation & Signal* `0x87`), cutting per-reaction storage by 50%–85% compared to `UTF-8`.
- **Pluggable, downloadable language packs**: Every language and symbol set lives in its own independent module under `modules-plugable/mind/language/` (for example `human/persian`, `human/latin`, `human/arabic`, `math/core-math`, `expressive/emotion`, `expressive/body-language`, `expressive/evaluation-signal`), declaring its Harf script ID and 128-slot `Sign` mapping as its Harf written-form projection rather than duplicating language ownership inside `harf`.

### 3. The 3-Octet Script-ID Space (4-Octet Characters): Experimental & Legacy Wrappers
The 4-octet tier (`Byte 1..3` = 3-octet script ID, `Byte 4` = `0xxxxxxx` character) provides over 2 million script IDs and serves two deliberate roles beyond deep script spaces:
- **Experimental languages range**: A dedicated sub-range of 3-octet script IDs is reserved for experimental, domain-specific, or community-created languages. Anyone may use this range, and software explicitly declares whether it supports a given experimental language.
- **Intentionally high-cost legacy `ASCII` wrapper**: If legacy `ASCII` bytes ever need to be carried verbatim inside Harf for convenience, `ASCII` is assigned a single **3-octet script ID** (making every wrapped `ASCII` byte a **4-octet** Harf character, with all 128 ASCII values `0x00..0x7F` fitting directly in the final `0xxxxxxx` octet), completely separate from Harf's native 2-octet Latin pack. Making legacy `ASCII` deliberately expensive (4 octets per byte) discourages casual misuse.

### 4. Single Canonical Home Without Suppressing Language Identity
Every distinct character has **one and only one** valid Harf encoding (no accidental duplicate or overlong encodings of the same character). At the same time, **distinct language-specific characters that share a mathematical meaning remain distinct characters**—for example, conceptual mathematical numeral `1` (1-octet Core Mathematics), Persian digit `۱` (2-octet Persian), and Latin digit `1` (2-octet Latin) have distinct identities beyond font rendering.

## Why Harf Makes These Design Choices

### 1. Why `1* 0` (VLQ) Framing Instead of `0 1*` or `UTF-8`'s Unary Prefix
By the Kraft–McMillan inequality, Harf's 1-bit-per-octet codeword lengths admit a **0-lookahead prefix-free code**. Orienting the framing bit as `1* 0` (`1` = prefix/script ID, `0` = final character octet) rather than `0 1*` keeps the exact same bit density and `0x80` fixed-width duality while gaining three properties at zero extra bit cost:
- **Instantaneous 0-byte lookahead**: A streaming decoder emits every character the instant it reads a `0xxxxxxx` octet—no waiting for the next character or EOF, eliminating interactive stream stalls.
- **Syntactic truncation detection**: Any compressed sequence cut off mid-character ends on a `1sssssss` prefix octet (never `0xxxxxxx`) and is immediately recognizable as incomplete, even when truncation occurs above Layer-1 transport (e.g., fixed-size database columns, log truncation, or torn writes).
- **Full 128-value character octet**: Because `0x80` only collides with `1xxxxxxx` prefix octets, the final `0xxxxxxx` octet retains all 128 values (`0x00..0x7F`), fitting full 128-character packs (including a verbatim 128-byte legacy ASCII wrapper) in a single script ID.

### 2. Minimizing Framing Overhead for Non-Latin Scripts and Core Mathematics
`UTF-8` spends a unary length prefix in Byte 1 (`110`, `1110`, `11110`) plus 2 bits (`10`) on every continuation byte, limiting 2-byte `UTF-8` to 1,920 non-ASCII code points. Harf's 1-bit framing yields 16,256 two-octet slots and 2,064,512 three-octet slots. Core mathematical symbols (`≠`, `≤`, `≥`, `∈`, `∀`, `∃`, `→`, `∑`, `∫`, `∞`) shrink from 3 bytes in `UTF-8` to **1 octet** in Harf (~66% smaller), 3-byte `UTF-8` scripts that fit in the 2-octet tier shrink to **2 octets** (~33% smaller), and 4-byte characters shrink to **3 octets** (~25% smaller).

*(Trade-off acknowledged honestly: scripts already 2 bytes in `UTF-8`—such as Persian/Arabic, Cyrillic, Greek, and Hebrew—remain 2 octets in Harf; BMP CJK/Hangul remain 3 octets; and pure Latin/English/code expands from 1 byte to 2 octets. Compact stateful/differential encodings such as `SCSU` and `BOCU-1`, or `UTF-8` paired with `zstd`/`Brotli`, achieve even higher raw compression at the cost of statefulness or full-stream decompression.)*

### 3. Stateless, BOM-Free, Endianness-Independent Decoding
Unlike unlabelled `UTF-16`/`UTF-32` (which require a BOM or byte-order agreement) or stateful shift encodings (`ISO-2022`, `SCSU`), Harf is strictly byte-oriented and stateless. From any byte offset in an uncorrupted compressed stream, scanning forward at most 3 octets to the next `0xxxxxxx` octet lands on an exact character end boundary (the next octet starts a fresh character); in an uncompressed stream, skipping at most 3 trailing `0x80` padding octets lands directly on the next 4-octet character boundary.

*(Terminology note: Because a 1-octet character `0xxxxxxx` has the same byte value as the final octet of a multi-octet character `1sssssss 0xxxxxxx`, compressed Harf is **prefix-free and boundary-synchronizable**, not a coding-theoretic "self-synchronizing code" that allows raw unverified `memchr`/`memmem` substring scanning. Substring search in compressed Harf must verify that the byte preceding a match is not a `1sssssss` prefix octet.)*

### 4. Deliberate Independence from Legacy `ASCII`
Harf does not attempt C/POSIX byte-level `ASCII` compatibility (NUL-termination, raw byte `/` or `\n` splitting, or `memcmp` code-point sorting). Inside Memar, strings are length-prefixed, text operations work on typed `Character` boundaries, and external encodings (`UTF-8`, `ASCII`) are transcoded explicitly at system boundaries.

## Comparison with ASCII, UTF-8, and Compact Unicode Encodings

| Property | ASCII | UTF-8 | SCSU / BOCU-1 | Harf (`1* 0` + `0x80`) |
| :--- | :--- | :--- | :--- | :--- |
| **1-octet space** | English + 33 teletype controls (128) | Same as ASCII (128) | Dynamic window / diff (~1 B/script) | Core Math & Universal Structural (128) |
| **2-octet capacity** | N/A | 1,920 (11 bits) | BMP CJK ~2 B | 16,256 (127 × 128) — 1 ID per language |
| **3-octet capacity** | N/A | 61,440 (16 bits) | Rare / supplementary | 2,064,512 (127² × 128) |
| **4-octet capacity** | N/A | 1,048,576 (21 bits) | Rare | 262,193,024 (127³ × 128) |
| **Stateless / BOM-free** | Yes | Yes | No (stateful / differential) | Yes |
| **0-byte lookahead (prefix-free)** | Yes | Yes | No | Yes |
| **Syntactic truncation detection** | N/A | Yes | Partial | Yes (truncated ends on `1sssssss`) |
| **Raw `memchr` / `memmem` safe** | Yes | Yes | No | No (must check preceding byte is not `1sssssss`) |
| **Fixed-width ↔ compressed duality** | N/A | Requires bit-repacking | No | Stateless `0x80` pad/strip (4-octet fixed) |

## Module Boundaries
- **Kernel (`modules/computer/codec/harf/`)**: Owns the Harf specification (`harf.md`), protocol contracts (`protocol/`), and error contracts (`errors/`). Contains **zero** language-specific character tables.
- **Language & symbol packs (`modules-plugable/mind/language/`)**: Owned by the [Language](../../../mind/language/language.md) domain (`Language_Pack` and `written-form/Sign_Written_Form`), where each language declares its signs and optional Harf script-ID / 128-slot mapping.
- **Legacy codec wrappers (`modules-plugable/computer/codec/harf/`)**: Reserved strictly for opt-in legacy codec compatibility wrappers unrelated to Memar's language model (such as `ascii-legacy`).
- **Character boundary ([Character](../character/character.md))**: A character and an octet are not numeric widths. Harf provides its own `Harf_Char` capsule satisfying `Character` without introducing a replacement abstraction for `Character`.

## Value for Memar's `Mind` and `Text` Domains
Although subword/lexical tokenization and semantic interpretation operate *above* the character codec, Harf provides a cleaner, more equitable substrate for both [Mind](../../../mind/mind.md) and [Text](../../../knowledge/text/text.md):
- **Eliminating UTF-8's multilingual "script tax"**: Empirical studies of byte-level BPE tokenizers show that UTF-8's 1-byte Latin vs. 2–4-byte non-Latin asymmetry inflates token counts and compute costs for non-Latin scripts by multiple factors. Treating all natural languages as equal 2-octet peers—with Core Mathematics at 1 octet and expressive languages (`emotion`, `body-language`, `evaluation-signal`) at 2 octets—gives cognitive pipelines a script-fair foundation.
- **O(1) homoglyph and script-mixing detection**: Because every non-math character explicitly carries its language prefix octet (`1sssssss`), mixed-script spoofing or accidental cross-language pollution (e.g., Cyrillic `а` inside Latin or Arabic `ي`/`ك` inside Persian) is detectable in O(1) per character without relying solely on large external confusable tables.
- **Additive pluggable languages for `Mind`**: Aligns directly with `Mind`'s *Compact Cognitive Foundation + Additive Pluggable Knowledge* architecture, allowing new natural, symbolic, or experimental languages to be attached as independent `Language_Pack` modules under `modules-plugable/mind/language/` without altering core framing.
- **Canonical stability for `Text`**: Removing BOMs, pre-OpenType presentation-form duplicates, and obsolete control-code clutter protects `Text`'s single-identity invariant ("one exact Text value resolves to one stable identity").

## References
- [ASCII](https://en.wikipedia.org/wiki/ASCII)
- [UTF-8 (RFC 3629)](https://www.rfc-editor.org/rfc/rfc3629)
- [UTF-16 (RFC 2781)](https://www.rfc-editor.org/rfc/rfc2781)
- [SCSU (UTS #6)](https://www.unicode.org/reports/tr6/)
- [BOCU-1 (UTN #6)](https://www.unicode.org/notes/tn6/)
