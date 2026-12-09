# Reaction
## Model
- `(thing)-[:get_reaction_by]->(user)`
- `(user)-[:reaction_to]->(thing)`
- The record: `UserID` is the PrimaryNode and `ReactionTo` the SecondaryNode ("any domain") — graph data that also stores a time series when the reaction changes.

## Policies (rules)
- "DataModel store user reaction to any content in the application such as laws, comments, products, ..." — the target is any domain.
- One unified `Type()` character: designed to transition from legacy Unicode Emoji `rune` values (like/dislike, 5-star ratings, emojis) to Harf's primary 2-octet expressive symbol packs — [Emotion (`0x85`)](../../../../mind/language/expressive/emotion/emotion.md), [Body Language (`0x86`)](../../../../mind/language/expressive/body-language/body-language.md), and [Evaluation & Signal (`0x87`)](../../../../mind/language/expressive/evaluation-signal/evaluation-signal.md) — so every reaction stores as a compact 2-octet `Harf_Char`. Both modules are coordinated to prepare this representation together.
- "It is also time series data that store user reaction in time if any changes to reaction occurred."

## Placement
- **Correct here — `modules-plugable/knowledge/reaction/edges/reaction` (already its home)** — the reaction record is this module's core edge; edge and its storage travel together (pluggable owns complete capability), as already filed in [reaction.md](../../reaction.md).
- **Not core knowledge:** reaction is an optional overlay on content/users — Question/Answer/Text hold the graph without it; removing it must not disturb them.
- **Time series stays attached to the reaction record for now;** whether an analytics module later mirrors it is an availability question (analytics is always pluggable — [analytics](../../../../../modules-plugable/economics/analytics/analytics.md)), not a reason to move the source of truth.

## Source
> Source: `modules-plugable/knowledge/reaction/edges/reaction/protocol/data_model.kh` (in code).
