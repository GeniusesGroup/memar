---
Title: "Harf Pack: Persian (پارسی)"
Labels: Draft
Start Date: 2026-12-09
---
# Harf Pack: Persian (پارسی)

## Assigned Script ID
- **2-octet Script ID**: `0x82` (`0x82 0x00..0x7F`, 128 curated core slots).
- **3-octet overflow**: Reserved for historical/classical Persian orthography and rare ligatures if ever needed.

## Curation Discipline
Per Harf's strict one-ID-per-language discipline in the 2-octet tier, this pack contains **only** characters that genuinely belong to Persian. Arabic-only variants such as `ي` (Arabic Yeh with two dots underneath), `ك` (Arabic Kaf), and `ة` (Tah Marbuta) are **deliberately excluded** and live exclusively in the `arabic` pack (`0x84`).

## Proposed 2-Octet Table (`0x82 0x00..0x7F`)

### 1. Core Persian Alphabet (32 letters + Alef Madda & Hamza forms, `0x00..0x27`)
- `0x00..0x20`: `آ`, `ا`, `ب`, `پ`, `ت`, `ث`, `ج`, `چ`, `ح`, `خ`, `د`, `ذ`, `ر`, `ز`, `ژ`, `س`, `ش`, `ص`, `ض`, `ط`, `ظ`, `ع`, `غ`, `ف`, `ق`, `ک`, `گ`, `ل`, `م`, `ن`, `و`, `ه`, `ی` (33 slots)
- `0x21..0x27`: `ء`, `أ`, `إ`, `ؤ`, `ئ`, `ۀ`, `ۂ` (Hamza & Heh-with-Yeh forms used in Persian orthography, 7 slots)

### 2. Persian Digits (`0x28..0x31`, 10 slots)
- `0x28..0x31`: `۰`, `۱`, `۲`, `۳`, `۴`, `۵`, `۶`, `۷`, `۸`, `۹`

### 3. Persian Diacritics / Harakat (`0x32..0x3F`, 14 slots)
- `0x32..0x3B`: `َ` (Zabar/Fatha), `ِ` (Zir/Kasra), `ُ` (Pish/Damma), `ً` (Tanvin Nasb), `ٍ` (Tanvin Jarr), `ٌ` (Tanvin Raf), `ّ` (Tashdid/Shadda), `ْ` (Sokun/Sukun), `ٰ` (Superscript Alef), `ٔ` (Hamza Above)
- `0x3C..0x3F`: *Reserved* for additional Persian vocalization marks (4 slots)

### 4. Persian Punctuation & Typography (`0x40..0x4F`, 16 slots)
- `0x40..0x4B`: `،` (ویرگول), `؛` (نقطه‌ویرگول), `؟` (علامت سؤال), `«`, `»`, `٪` (درصد فارسی), `٫` (ممیز اعشار فارسی), `٬` (جداکننده هزارگان), `ـ` (کشیده / Tatweel), `﷼` (ریال), `؋`, `؍`
- `0x4C..0x4F`: *Reserved* (4 slots)

### 5. Reserved Headroom (`0x50..0x7F`, 48 slots)
- Reserved for future vetted Persian typographic/orthographic characters without spilling into the 3-octet tier.
