## Reaction
Reaction (emotion, body-language gesture, evaluation/rating signal) is an optional overlay on content/users. Home: `modules-plugable/knowledge/reaction` — not kernel knowledge.

## Character Representation (Harf Alignment)
Reaction symbols are designed to align with Harf's primary 2-octet expressive symbol languages under `modules-plugable/mind/language/expressive/` rather than legacy 4–15 byte Unicode Emoji sequences:
- [Emotion & Expression (`0x85`)](../../mind/language/expressive/emotion/emotion.md)
- [Body Language & Gestures (`0x86`)](../../mind/language/expressive/body-language/body-language.md)
- [Evaluation & Signal (`0x87`)](../../mind/language/expressive/evaluation-signal/evaluation-signal.md)

Both `reaction` and these language packs are developed together so every reaction value can be stored as a compact 2-octet `Harf_Char`.

## Dictionary
reaction  [rɪ'ækʃn]

n.
1. a response that reveals a person's feelings or attitude
2. a bodily process occurring due to the effect of some foregoing stimulus or agent
3. (chemistry) a process in which one or more substances are changed into others
4. an idea evoked by some experience
5. doing something in opposition to another way of doing it that you don't like
6. extreme conservatism in political or social matters
7. (mechanics) the equal and opposite force that is produced when any force is applied to a body
