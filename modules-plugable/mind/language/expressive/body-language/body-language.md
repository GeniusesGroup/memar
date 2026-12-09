---
Title: "Harf Pack: Body Language & Gestures (زبان بدن)"
Labels: Draft
Start Date: 2026-12-09
---
# Harf Pack: Body Language & Gestures (زبان بدن)

## Assigned Script ID
- **2-octet Primary Script ID**: `0x86` (`0x86 0x00..0x7F`, 128 curated slots).

## Why a Primary 2-Octet Language?
Physical gestures—such as thumbs-up, applause, waving, nodding, shrugging, and pointing—are among the most frequently sent symbols in messaging and in Memar's [`reaction`](../../../../knowledge/reaction/reaction.md) domain. Assigning Body Language a primary 2-octet Harf ID makes every gesture 2 octets (instead of 4–15+ bytes in `UTF-8` with skin-tone/gender ZWJ modifiers), while keeping visual rendering attributes (skin tone, handedness, illustration style) in the presentation/font layer rather than bloating the character set.

## Scientific Foundation
This 128-slot vocabulary is structured around **Ekman & Friesen's (1969) Kinesics Taxonomy** (*The Repertoire of Nonverbal Behavior*, Semiotica):
1. **Emblems**: Deliberate, culturally shared gestures with precise word-equivalent meanings (thumbs up/down, nod, head shake, wave, applause, OK, peace, bow, handshake).
2. **Illustrators**: Speech-accompanying gestures that depict direction, scale, quantity, or emphasis (pointing, pinching, open palms, counting).
3. **Regulators**: Gestures that govern conversational flow and turn-taking (raising hand, cupping ear, stop palm, beckoning, pause/time-out).
4. **Adaptors & Postural Displays**: Self-directed or whole-body postures expressing attitude or physical state (shrug, facepalm, folded arms, sigh, stretch, kneel, stand tall).

## Proposed 2-Octet Table (`0x86 0x00..0x7F`)

### 1. Emblems — Social, Agreement & Greeting Gestures (`0x00..0x27`, 40 slots)
- `0x00..0x13`: Thumbs Up (approve), Thumbs Down (disapprove), Clap / Applause, Wave Hello, Wave Goodbye, Handshake, Fist Bump, High Five, Salute, Bow (respect), Folded Hands (thanks/please), Hug, Heart Hands, Raised Fist (solidarity), Peace / Victory Sign, OK Sign, Crossed Fingers (hope), Call-Me Gesture, Kiss Blow, Open Arms (welcome)
- `0x14..0x27`: Head Nod (yes), Head Shake (no), Shush / Finger on Lips (silence), Finger Wag (warning/no), Pinch-Check / Chef's Kiss (perfection), Snap Fingers, Rock-On / Celebration, Vulcan / Peace Greeting, Hand Over Heart (sincerity), Tip Hat, Pat on Back, Pinky Promise, Prayer / Reverence, Flexed Arm (strength), Raised Both Hands (celebration), Palm-Up Offer, Check-Wrist (time), Writing Hand, Signing Hand, Wipe Brow (phew)

### 2. Illustrators — Deictic, Directional & Quantitative (`0x28..0x43`, 28 slots)
- `0x28..0x37`: Point Up, Point Down, Point Left, Point Right, Point Forward (you), Point Self (me), Point Back, Beckon / Come Here, Push Away, Stop Palm, Halt Both Hands, Pinch Small, Spread Wide (large), Measure Height, Balance Scales (weighing), Circular Motion (continue/repeat)
- `0x38..0x43`: Count One, Count Two, Count Three, Count Four, Count Five, Zero / Empty Hand, Split / Divide Gesture, Bring Together, Cut-Off / Slice, Trace Path, Frame / Quote Hands, Emphasis Beat

### 3. Regulators — Conversational Flow & Attention (`0x44..0x57`, 20 slots)
- `0x44..0x57`: Raise Hand (request turn), Time-Out / Pause (T-hands), Slow Down (palms pressing down), Speed Up (rolling hands), Cup Ear (listen/speak up), Cover Ears, Cover Eyes, Peek Through Fingers, Direct Gaze / Eye Contact, Look Away, Eyebrow Flash (recognition), Lean In (attentive), Lean Back (detached), Chin Rest (listening), Finger on Chin (pondering), Beckon Closer, Dismissive Wave, Yield Floor (after you), Check-In Tap, Hold On (one finger up)

### 4. Adaptors & Whole-Body Postures (`0x58..0x6B`, 20 slots)
- `0x58..0x6B`: Shrug (don't know), Facepalm, Head in Hands, Arms Crossed (defensive), Hands on Hips (assertive), Hands Behind Back, Stand Tall, Sit Relaxed, Crouch / Kneel, Walk, Run, Jump (joy/startle), Dance, Stretch, Yawn Posture, Rub Eyes, Scratch Head (puzzled), Tremble / Shiver, Deep Breath / Exhale, Rest / Recline

### 5. Reserved Headroom (`0x6C..0x7F`, 20 slots)
- Reserved for vetted cross-cultural gestures and sign-language primitives.
