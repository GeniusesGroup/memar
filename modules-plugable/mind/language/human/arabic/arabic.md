---
Title: "Harf Pack: Arabic (العربية)"
Labels: Draft
Start Date: 2026-12-09
---
# Harf Pack: Arabic (العربية)

## Assigned Script ID
- **2-octet Script ID**: `0x84` (`0x84 0x00..0x7F`, 128 curated core slots).
- **3-octet overflow**: Classical/Quranic annotation marks and extended Arabic-script regional characters continue in the 3-octet tier.

## Curation Discipline
This pack contains authentic Arabic letters, digits, and diacritics—including Arabic-specific forms (`ي`, `ك`, `ة`, `ى`, `أ`, `إ`, `آ`, `ؤ`, `ئ`) that are deliberately kept separate from the `persian` pack (`0x82`).

## Proposed 2-Octet Table (`0x84 0x00..0x7F`)

### 1. Core Arabic Alphabet & Hamza/Ta-Marbuta Forms (`0x00..0x24`, 37 slots)
- `0x00..0x1B`: `ا`, `ب`, `ت`, `ث`, `ج`, `ح`, `خ`, `د`, `ذ`, `ر`, `ز`, `س`, `ش`, `ص`, `ض`, `ط`, `ظ`, `ع`, `غ`, `ف`, `ق`, `ك`, `ل`, `م`, `ن`, `ه`, `و`, `ي` (28 core Arabic letters)
- `0x1C..0x24`: `ء`, `آ`, `أ`, `إ`, `ؤ`, `ئ`, `ة`, `ى`, `ٱ` (9 orthographic forms)

### 2. Arabic-Indic Digits (`0x25..0x2E`, 10 slots)
- `0x25..0x2E`: `٠`, `١`, `٢`, `٣`, `٤`, `٥`, `٦`, `٧`, `٨`, `٩`

### 3. Arabic Harakat / Tashkeel (`0x2F..0x3C`, 14 slots)
- `0x2F..0x38`: `َ` (Fatha), `ِ` (Kasra), `ُ` (Damma), `ً` (Fathatan), `ٍ` (Kasratan), `ٌ` (Dammatan), `ّ` (Shadda), `ْ` (Sukun), `ٰ` (Superscript Alef), `ٓ` (Maddah Above)
- `0x39..0x3C`: *Reserved* (4 slots)

### 4. Arabic Punctuation & Typography (`0x3D..0x4A`, 14 slots)
- `0x3D..0x46`: `،`, `؛`, `؟`, `ـ` (Tatweel), `٪`, `٫`, `٬`, `«`, `»`, `۝`
- `0x47..0x4A`: *Reserved* (4 slots)

### 5. Reserved Headroom (`0x4B..0x7F`, 53 slots)
- Reserved for vetted Arabic orthographic characters without spilling into the 3-octet tier.
