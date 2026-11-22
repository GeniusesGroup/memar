---
Title: "Label Rule — No Mint From Free Text"
Labels: Draft
Start Date: 2026-11-22
---
# Label Rule — No Mint From Free Text
A rule held for [Label](../../label.md).

## The rule
- **A Label identity is made only by declaring the word** under the owning module's `labels/` (or by the ratified path that document states). Runtime code does not mint a Label from an arbitrary string.
- **A service or widget that finds-or-mints a stable identity for an IR surface is not Label's.** That identity is a Term (or the owning module's name for it) under likeness, lexer, or retrieval — never `Label_Intern`, never a free lexicon under this module.
- **Turning a person's written word into a Label is resolve-or-refuse:** `Label_Resolve` (and its compositions) return a declared Label or refuse with the declaration to write. They do not create the declaration.
- **Likeness and retrieval signatures key on Terms**, not on undeclared Labels. Importing `Label` / `Labels` into those modules is allowed only for **declared** vocabulary the caller already resolved.

## Why it exists
Agents treated Fold→Lex→Intern as “breaking text into Labels,” which contradicted [Where labels are declared](../../label.md#where-labels-are-declared) and taught that anyone's text becomes a Label. Owner correction, task `20261107-T131620Z-23216`.

## Keep it or drop it
An organization that wants a free tagging lexicon still separates that lexicon from Memar Label, or declares each tag as a Label under the owning domain.

## What this rule does not claim
- It does not forbid attaching a declared Label to a thing at runtime (`Label_Attach` and kin).
- It does not own Term's contract; likeness (or lexer) does.
