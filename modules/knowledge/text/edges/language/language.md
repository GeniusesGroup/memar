# Language

## Model

- `(text)-[:text_language]->(language)` — the target is the core Language identity; the human-language family classifies it when the human-facing model needs that distinction.

## Policies (rules)

- Translation language text use in `Localization`.
- A `thing` relate to text by e.g. `title` and this `text` relate to each `Localization` text by this label.
