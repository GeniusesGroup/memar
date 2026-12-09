---
Title: "Token"
Labels: Draft
Start Date: "2026-12-08"
---
# Token

## Abstract
**Token** is a modality-neutral discrete unit of cognitive or computational representation: one identifiable, addressable piece produced when a representation (text, audio frame, image patch, sensor frame, discrete motor-action step, or learned model element) is structured for cognitive processing. It is not Text, not a Language sign system, not a security/auth token (`modules/computer/token`), and not a provider-native integer vocabulary code.

## Explanation

### Boundary
A `Token` has a [`Token_Identifier`](protocol/identifier.kh) and an ordinal position when placed in a segmented sequence (`GetTokenOffsetInSequence`). Carrier-specific spelling, media identity, or learned-model participation belongs to the elevating owner:
- [`Text`](../../knowledge/text/text.md) elevates `Token` for lexical tokenization ([`tokens` edge](../../knowledge/text/edges/tokens/tokens.md)), attaching `Observer_Text_Identifier` for exact spelling and text-relative offsets.
- [`Language`](../language/language.md) models conventional sign systems and `Expression_Sign_Occurrence`; a lexical text token may correspond to a language sign occurrence, whereas non-linguistic tokens (an image patch, an audio frame, a sensor reading, or a discrete action token) are still `Token`s without belonging to a Language.
- [`Learning`](../learning/learning.md) elevates `Token` as [`Parameter`](../learning/protocol/parameter.kh) for learned model states.

### Parameter as a Specialization of Token (and Observability by Design)
In Memar, a **[`Parameter`](../learning/protocol/parameter.kh)** is **a special kind of `Token`** — not a fundamentally opposite ontology:
- The opacity often attributed to parameters ("not externally addressable", "cannot be updated or revoked without retraining/forgetting workarounds") is a **limitation of particular black-box neural implementations**, not an intrinsic property of `Parameter` or Memar's model.
- A cognitive model can be modeled and engineered with a **transparent, observable relation graph** ([`Parameter_Relation`](../learning/protocol/parameter-relation.kh) and [`Observer_Parameter_Correspondence`](../learning/protocol/parameter.observers.kh)) exposing which weights/relations formed between which parameters and which tokens they correspond to.
- Per general systems principles, **performing an observation imposes a cost on the system**, whereas **being structurally prepared for observation** (modeling clean `Observer` contracts from the start) incurs **zero runtime execution cost until the system is actually observed**.

### What This Module Does Not Own
- Text bodies, lexical-model identity, or the `tokens_by` relation — [`Text`](../../knowledge/text/text.md).
- Language signs, scripts, and conventions — [`Language`](../language/language.md).
- Learned `Parameter` specializations, `Parameter_Relation`s, `Learning_Model_State`, and compiled capability artifacts — [`Learning`](../learning/learning.md).
- Cryptographic/authentication access tokens — [`Computer → Token`](../../computer/token/token.md).
- Vendor LLM token-count estimation and provider vocabulary integer IDs — [`bundles/memar_adaptor/llm_cache/`](../../../bundles/memar_adaptor/llm_cache/).
