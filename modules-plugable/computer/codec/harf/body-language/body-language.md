---
Title: "Harf Pack: Body Language & Gestures (زبان بدن)"
Labels: Draft
Start Date: 2026-12-09
---
# Harf Pack: Body Language & Gestures (زبان بدن)

## Assigned Script ID
- **3-octet Script ID**: `0x81 0x82` (`0x81 0x82 0x00..0x7F`, 128 curated slots).

## Why a Dedicated Semantic Symbol Language?
Physical gestures and posture communicate distinct pragmatic intent (greeting, agreement, negation, direction, caution, applause) independent of facial emotion. Separating Body Language into its own 128-slot semantic symbol language keeps each expressive vocabulary focused, discoverable, and aligned with a single keyboard/palette layer.

## Proposed 3-Octet Categories (`0x81 0x82 0x00..0x7F`)
- `0x00..0x1F` (32 slots): **Greetings, Agreement & Social Signals** (wave, handshake, bow, nod, thumbs-up, thumbs-down, applause, folded hands)
- `0x20..0x3F` (32 slots): **Directional & Deictic Gestures** (point up/down/left/right, beckon, stop palm, raise hand, pinch, hold)
- `0x40..0x5F` (32 slots): **Posture & Movement** (walk, run, sit, stand, shrug, facepalm, stretch, rest)
- `0x60..0x7F` (32 slots): **Reserved Headroom** (32 slots for vetted cross-cultural gestures and sign-language primitives)
