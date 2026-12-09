---
Title: "Harf Pack: Emotion & Expression (زبان احساس)"
Labels: Draft
Start Date: 2026-12-09
---
# Harf Pack: Emotion & Expression (زبان احساس)

## Assigned Script ID
- **2-octet Primary Script ID**: `0x85` (`0x85 0x00..0x7F`, 128 curated slots).

## Why a Primary 2-Octet Language?
Emotional expressions are among the highest-frequency units in modern digital writing and are a primary symbol source for Memar's [`reaction`](../../../../knowledge/reaction/reaction.md) domain. In `UTF-8`, emotional Emoji cost 4 bytes (and up to 15+ bytes for ZWJ sequences). Elevating Emotion to a primary 2-octet Harf language cuts storage and wire cost by 50%–85% while replacing Unicode's ad-hoc Emoji catalog with a taxonomy grounded in affective science.

## Scientific Foundation
This 128-slot vocabulary synthesizes two established empirical frameworks:
1. **Robert Plutchik's Wheel of Emotions (2001)**: 8 primary opposing emotion axes × 3 intensity levels (mild, base, intense) = **24 structured intensity forms**, plus primary dyads.
2. **Cowen & Keltner's 27 Distinct Emotional Categories (PNAS, 2017)**: Empirically validated self-reported states bridging continuous affective gradients (admiration, adoration, aesthetic appreciation, amusement, anger, anxiety, awe, awkwardness, boredom, calmness, confusion, craving, disgust, empathic pain, entrancement, excitement, fear, horror, interest, joy, nostalgia, relief, romance, sadness, satisfaction, sexual desire, surprise).

Rendering style (facial illustration, minimalism, color palette) belongs to fonts and UI themes—never duplicated as separate code points.

## Proposed 2-Octet Table (`0x85 0x00..0x7F`)

### 1. Plutchik's 8 Primary Axes × 3 Intensities (`0x00..0x17`, 24 slots)
- `0x00..0x02` — **Joy axis**: Serenity (mild), Joy (base), Ecstasy (intense)
- `0x03..0x05` — **Trust axis**: Acceptance (mild), Trust (base), Admiration (intense)
- `0x06..0x08` — **Fear axis**: Apprehension (mild), Fear (base), Terror (intense)
- `0x09..0x0B` — **Surprise axis**: Distraction (mild), Surprise (base), Amazement (intense)
- `0x0C..0x0E` — **Sadness axis**: Pensiveness (mild), Sadness (base), Grief (intense)
- `0x0F..0x11` — **Disgust axis**: Boredom (mild), Disgust (base), Loathing (intense)
- `0x12..0x14` — **Anger axis**: Annoyance (mild), Anger (base), Rage (intense)
- `0x15..0x17` — **Anticipation axis**: Interest (mild), Anticipation (base), Vigilance (intense)

### 2. Positive, Social & Aesthetic States (`0x18..0x33`, 28 slots)
- `0x18..0x27`: Amusement, Laughter, Excitement, Enthusiasm, Satisfaction, Contentment, Calmness, Relief, Pride, Triumph, Gratitude, Love, Adoration, Romance, Affection, Compassion
- `0x28..0x33`: Empathy, Aesthetic Appreciation, Awe, Wonder, Entrancement, Inspiration, Hope, Optimism, Confidence, Playfulness, Humor, Warmth

### 3. Cognitive, Ambiguous & Reflective States (`0x34..0x47`, 20 slots)
- `0x34..0x47`: Neutral, Curious, Thinking, Contemplative, Focused, Determined, Doubtful, Skeptical, Confused, Perplexed, Awkward, Embarrassed, Shy, Nostalgic, Wistful, Bittersweet, Indifferent, Craving, Longing, Speechless

### 4. Distress, Vulnerability & Negative Social States (`0x48..0x63`, 28 slots)
- `0x48..0x57`: Anxiety, Nervousness, Stress, Overwhelmed, Panic, Horror, Dread, Disappointment, Regret, Remorse, Guilt, Shame, Humiliation, Empathic Pain, Heartbreak, Loneliness
- `0x58..0x63`: Despair, Hopelessness, Frustration, Impatience, Irritation, Contempt, Jealousy, Envy, Resentment, Exhaustion, Fatigue, Sleepiness

### 5. Reserved Headroom (`0x64..0x7F`, 28 slots)
- Reserved for vetted affective states without spilling into the 3-octet tier.
