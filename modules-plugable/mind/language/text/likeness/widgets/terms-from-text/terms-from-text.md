# Terms From Text

The [widget](protocol/terms-from-text.kh) produces retrieval Terms from a Text.
It folds the text, selects surfaces in the folded view and interns them through
Term_Intern. It returns each Term once in first-seen order and refuses an empty
result. Term identity belongs to the interner.

## Selection policy

The Python realization uses a retrieval heuristic. A run in the listed ranges
produces overlapping adjacent pairs. The ranges are U+4E00–9FFF, U+3400–4DBF,
U+3040–30FF, U+0E00–0E7F, U+0E80–0EFF, U+1780–17FF and U+1000–109F.
Other alphanumeric runs produce a surface when their length is between 2 and
40 inclusive. An alphanumeric run starting outside those ranges can include
characters inside them. Separators and out-of-policy runs are omitted.

For example, the paired policy proposes 甲乙 and 乙丙 for 甲乙丙. These surfaces
can overlap and need not be Signs of any Language. The widget does not identify
the language or invoke its Lexer. The policy is local to retrieval and does not
define a general linguistic segmentation contract.

Folding can change coordinates. Positions in the folded view cannot be used as
positions in the original text without a mapping. The widget returns Terms and
does not expose positions. Indexing and querying must use compatible folding,
selection and interning policies. Changing those policies can require rebuilding
the derived index. Python's Unicode character properties can vary by version.

See [Text](/modules/mind/language/text/text.md) and
[Text Likeness](../../likeness.md). Conformance of the Python realization to the
Khayyam contract remains to be verified.
