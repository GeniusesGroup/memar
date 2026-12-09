---
Title: "Harf Pack: Latin"
Labels: Draft
Start Date: 2026-12-09
---
# Harf Pack: Latin

## Assigned Script ID
- **2-octet Script ID**: `0x83` (`0x83 0x00..0x7F`, 128 curated core slots).
- **3-octet overflow**: Extended European, Vietnamese, African, phonetic (IPA), and historic Latin characters continue in the 3-octet tier.

## Curation Discipline
This pack is Harf's native Latin language pack—completely independent of legacy `ASCII` (which lives separately as an intentionally high-cost 4-octet wrapper in `ascii-legacy`). Shared structural punctuation and conceptual math operators live in `core-math` (`0x00..0x7F`) rather than being duplicated here.

## Proposed 2-Octet Table (`0x83 0x00..0x7F`)

### 1. Core Latin Uppercase (`0x00..0x19`, 26 slots)
- `0x00..0x19`: `A`..`Z`

### 2. Core Latin Lowercase (`0x1A..0x33`, 26 slots)
- `0x1A..0x33`: `a`..`z`

### 3. Latin Script Digits (`0x34..0x3D`, 10 slots)
- `0x34..0x3D`: `0`..`9` (Latin-script orthographic digits, distinct from 1-octet conceptual mathematical numerals in `core-math`)

### 4. High-Frequency Extended Latin Letters (`0x3E..0x6F`, 50 slots)
- Curated high-frequency diacritic/ligature letters used across major Latin-script languages (e.g., `À Á Â Ã Ä Å Æ Ç È É Ê Ë Ì Í Î Ï Ñ Ò Ó Ô Õ Ö Ø Ù Ú Û Ü Ý ß` and lowercase counterparts `à á â ã ä å æ ç è é ê ë ì í î ï ñ ò ó ô õ ö ø ù ú û ü ý ÿ`).

### 5. Reserved Headroom (`0x70..0x7F`, 16 slots)
- Reserved for vetted core Latin orthographic characters; all further Latin extensions live in the 3-octet tier.
