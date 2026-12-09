---
Title: "Harf Pack: Core Mathematics & Universal Structural Notation"
Labels: Draft
Start Date: 2026-12-09
---
# Harf Pack: Core Mathematics & Universal Structural Notation

## Assigned Script IDs
- **1-octet space (no prefix)**: `0x00..0x7F` (128 slots) — Core Mathematics & Universal Structural Notation.
- **2-octet Extended Mathematics ID**: `0x81` (`0x81 0x00..0x7F`, 128 additional slots) — Extended Mathematical Operators, Arrows, and Relations.
- **3-octet overflow**: Reserved for specialized mathematical domains (tensors, category theory, advanced logic) as needed.

## Scope & Boundary
This pack defines the script-neutral conceptual language of Harf. No natural-script letters (such as Greek `α, β, π` or Latin `x, y`) and no script-specific digits (`۱`, `١`, `1`) are placed here; numerals `0..9` in this pack represent pure conceptual mathematical values independent of any human script's glyph convention.

## Proposed 1-Octet Table (`0x00..0x7F`)

### 1. Universal Structural & Text Controls (`0x00..0x17`, 24 slots)
| Code | Name | Role |
| :---: | :--- | :--- |
| `0x00` | `NULL` | Empty / sentinel structural unit |
| `0x01` | `SPACE` | Word separator |
| `0x02` | `NBSP` | Non-breaking space |
| `0x03` | `TAB` | Horizontal tabulation |
| `0x04` | `NEWLINE` | Line break (`LF`) |
| `0x05` | `NEWPAGE` | Page break (`FF`) |
| `0x06` | `ZWNJ` | Zero-width non-joiner (نیم‌فاصله) |
| `0x07` | `ZWJ` | Zero-width joiner |
| `0x08` | `LRM` | Left-to-right mark |
| `0x09` | `RLM` | Right-to-left mark |
| `0x0A` | `LRI` | Left-to-right isolate |
| `0x0B` | `RLI` | Right-to-left isolate |
| `0x0C` | `FSI` | First-strong isolate |
| `0x0D` | `PDI` | Pop directional isolate |
| `0x0E` | `SHY` | Soft hyphen |
| `0x0F` | `REPLACEMENT` | Replacement character (``) |
| `0x10..0x17` | *Reserved* | Future universal structural controls (8 slots) |

### 2. Conceptual Mathematical Numerals (`0x18..0x21`, 10 slots)
- `0x18..0x21`: Conceptual numerals `0, 1, 2, 3, 4, 5, 6, 7, 8, 9` (script-neutral mathematical values).

### 3. Universal Delimiters & Structural Punctuation (`0x22..0x3F`, 30 slots)
- `0x22..0x29`: `(`, `)`, `[`, `]`, `{`, `}`, `⟨`, `⟩`
- `0x2A..0x35`: `.`, `,`, `:`, `;`, `"`, `'`, `/`, `\`, `|`, `‖`, `_`, `…`
- `0x36..0x3F`: `?`, `!`, `—`, `–`, `@`, `#`, `%`, `°`, `′`, `″`

### 4. Core Arithmetic, Algebra, Set Theory, Logic & Calculus (`0x40..0x7F`, 64 slots)
- **Arithmetic & Equality (`0x40..0x53`)**: `+`, `-`, `×`, `÷`, `±`, `∓`, `=`, `≠`, `<`, `>`, `≤`, `≥`, `≈`, `≡`, `≢`, `∝`, `^`, `√`, `·`, `∘`
- **Set Theory (`0x54..0x63`)**: `∈`, `∉`, `∋`, `⊂`, `⊃`, `⊆`, `⊇`, `⊄`, `∪`, `∩`, `∖`, `∅`, `△`, `⊕`, `⊗`, `×` (Cartesian/cross reserved slot or `℘` power set)
- **Logic & Quantifiers (`0x64..0x71`)**: `∀`, `∃`, `∄`, `¬`, `∧`, `∨`, `⊻`, `⇒`, `⇐`, `⇔`, `⊢`, `⊨`, `⊤`, `⊥`
- **Calculus, Arrows & Constants (`0x72..0x7F`)**: `∞`, `∑`, `∏`, `∫`, `∮`, `∂`, `∇`, `→`, `←`, `↔`, `↦`, `lim`-arrow / `↑`, `↓`, `∴`
