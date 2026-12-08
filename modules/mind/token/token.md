---
Title: "Token"
Labels: Draft
Start Date: "2026-12-08"
---
# Token

## Abstract
**Token** is a discrete unit in a segmented sequence: one identifiable piece produced when a representation is divided for use by cognitive or computational processes. It is not Text, not a Language sign system, and not a provider-native integer code.

## Explanation

### Boundary
A token has a [Token_Identifier](protocol/identifier.kh). An occurrence may also carry position in its sequence. The unit may be realized as text spelling, an audio frame, an image patch, or another carrier; those carriers belong to their owners. [Text](../../knowledge/text/text.md) elevates Token for lexical tokenization ([tokens edge](../../knowledge/text/edges/tokens/tokens.md)): it may attach a Text identity for exact spelling and text-relative offsets. Transform capacity counts and provider vocabulary maps are not this module's subject.

### What this module does not own
- Text bodies, lexical-model identity, or the `tokens_by` relation — Text.
- Language signs and conventions — [Language](../language/language.md).
- Learned artifacts that consume token sequences — [Learning](../learning/learning.md) and [Transform](../transform/transform.md).
