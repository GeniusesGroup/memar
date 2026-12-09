---
Title: "Harf Pack: Evaluation & Signal (زبان ارزیابی و نشانه‌ها)"
Labels: Draft
Start Date: 2026-12-09
---
# Harf Pack: Evaluation & Signal (زبان ارزیابی و نشانه‌ها)

## Assigned Script ID
- **2-octet Primary Script ID**: `0x87` (`0x87 0x00..0x7F`, 128 curated slots).

## Why a Primary 2-Octet Language?
Alongside `emotion` (`0x85`) and `body-language` (`0x86`), modern collaborative systems—and specifically Memar's [`reaction`](../../../../knowledge/reaction/reaction.md) domain—rely heavily on **non-facial, non-bodily evaluative and signaling symbols**: star ratings, likes/hearts, checkmarks, warnings, pins, bookmarks, priority badges, awards, and status markers. Giving Evaluation & Signal its own primary 2-octet Harf pack keeps `emotion` and `body-language` conceptually pure while ensuring every reaction type in Memar fits in a uniform 2-octet `Harf_Char`.

## Proposed 2-Octet Table (`0x87 0x00..0x7F`)

### 1. Ratings, Scores & Scales (`0x00..0x17`, 24 slots)
- `0x00..0x07`: Empty Star, Half Star, Full Star, Rating 1/5, Rating 2/5, Rating 3/5, Rating 4/5, Rating 5/5
- `0x08..0x17`: Upvote, Downvote, Neutral Vote, Plus-One, Minus-One, Hundred / Perfect Score, Top / Peak, Bottom / Low, Rising Trend, Falling Trend, Stable Trend, Bronze Tier, Silver Tier, Gold Tier, Platinum Tier, Verified Score

### 2. Approval, Decision & Workflow Signals (`0x18..0x33`, 28 slots)
- `0x18..0x27`: Check / Approved, Double Check / Confirmed, Cross / Rejected, Question / Needs Clarification, Exclamation / Attention, Warning / Caution, Prohibited / Blocked, Stop / Halt, Pending / Hourglass, In Progress / Spinner, Done / Completed, Locked, Unlocked, Pinned, Bookmarked, Flagged
- `0x28..0x33`: Endorsed, Disputed, Abstain, Merged, Archived, Draft, Deprecated, Superseded, Urgent / Siren, Bug / Defect, Fix / Wrench, Shield / Secure

### 3. Affective & Social Reaction Tokens (`0x34..0x4F`, 28 slots)
- `0x34..0x4F`: Heart / Like, Broken Heart, Sparkling Heart, Fire / Hot, Rocket / Launch, Lightbulb / Insight, Brain / Smart, Target / Bullseye, Trophy / Award, Medal, Crown, Gem / Valuable, Party / Celebration, Confetti, Gift, Bell / Notify, Megaphone / Announce, Magnet / Attract, Compass / Direction, Anchor / Grounded, Seed / New Idea, Sprout / Growing, Tree / Mature, Key / Crucial, Link / Connected, Puzzle / Fit, Scale / Fair, Balance / Harmony

### 4. Status, Presence & Priority Indicators (`0x50..0x63`, 20 slots)
- `0x50..0x63`: Online, Idle, Busy, Offline, Do Not Disturb, Priority Low, Priority Medium, Priority High, Priority Critical, Info, Tip, Note, Important, Secret / Eye-Off, Visible / Eye-On, Public / Globe, Private / Home, Sync, Refresh, Heartbeat / Healthy

### 5. Reserved Headroom (`0x64..0x7F`, 28 slots)
- Reserved for vetted evaluative and signaling primitives.
