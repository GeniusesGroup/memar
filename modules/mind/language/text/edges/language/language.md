# Language

## Model

- `(text)-[:text_language]->(language)` — the target is the core Language identity; the human-language family classifies it when the human-facing model needs that distinction.
- The relation contract is [`Text_Language`](protocol/text-language.kh). It composes the Text and Language identity observers, so this edge owns the text-to-language association while Language owns only its shared identity.
- Text is a value or expression that can be formed under a Language; it is not the Language system. This edge assigns language to the Text value. Content that refers to that Text does not itself become a Language or acquire a competing `Content_Language` relation. A non-text expression needs a relation in its own owning domain only if its model requires one.

## Policies (rules)

- Translation language text use in `Localization`.
- A `thing` relate to text by e.g. `title` and this `text` relate to each `Localization` text by this label.
