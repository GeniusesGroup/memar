---
Title: "Token"
Labels: Draft
Start Date: "2026-12-08"
---
# Token

## Abstract
**Token** is a modality-neutral discrete unit in a segmented representation sequence: one identifiable, addressable piece produced when a representation (text, audio frame, image patch, sensor frame, or discrete motor-action step) is divided for cognitive or computational processing. It is not Text, not a Language sign system, not a security/auth token (`modules/computer/token`), and not a provider-native integer vocabulary code.

## Explanation

### Boundary
A `Token` has a [`Token_Identifier`](protocol/identifier.kh) and an ordinal position within its segmented sequence (`GetTokenOffsetInSequence`). Carrier-specific spelling or media identity belongs to the owner of that carrier:
- [`Text`](../../knowledge/text/text.md) elevates `Token` for lexical tokenization ([`tokens` edge](../../knowledge/text/edges/tokens/tokens.md)), attaching `Observer_Text_Identifier` for exact spelling and text-relative offsets.
- [`Language`](../language/language.md) models conventional sign systems and `Expression_Sign_Occurrence`; a lexical text token may correspond to a language sign occurrence, whereas non-linguistic tokens (an image patch, an audio frame, a sensor reading, or a discrete action token) are still `Token`s without belonging to a Language.

### Token vs. Parameter (`Model_State`)
In modern neural/cognitive architectures, **Tokens** (externalized discrete units in a segmented working sequence) and **Parameters** (folded weights inside a learned [`Model_State`](../learning/protocol/model-state.kh)) participate in the same associative computational substrate, yet they are **distinct operational abstractions**:
- A **Token** is discrete, externally addressable, sequence-positioned, provenance-bearing, composable with precedence, and individually revocable per act.
- A **Parameter** is internalized, distributed, and folded into a model's learned state; it cannot be individually cited or revoked without recompilation/forgetting mechanisms (`Deletion Tuning`, `SGTM`, or adapter detachment in [Learning](../learning/learning.md)).

### What This Module Does Not Own
- Text bodies, lexical-model identity, or the `tokens_by` relation — [`Text`](../../knowledge/text/text.md).
- Language signs, scripts, and conventions — [`Language`](../language/language.md).
- Learned parameters, model states, and compiled capability artifacts — [`Learning`](../learning/learning.md).
- Cryptographic/authentication access tokens — [`Computer → Token`](../../computer/token/token.md).
- Vendor LLM token-count estimation and provider vocabulary integer IDs — [`bundles/memar_adaptor/llm_cache/`](../../../bundles/memar_adaptor/llm_cache/).
