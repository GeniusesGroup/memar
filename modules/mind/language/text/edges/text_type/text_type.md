# Text type
This edge assigns semantic Label categories to Text values. The canonical Type of Text record nodes used by `Content_Component` is the separate `Text_Record_Type` in `protocol/text-record-type.kh`; it is also the Text module identity and is not one of these categories.

## Model
- `(label)-[:text_type]->(---)`
- `(text)-[:text_type_is]->(text_type)`
- `(text)-[:text_type_is]->(label)-[:text_type]->(---)`

## Policies (rules)
- Each text MUST have a specific type.
