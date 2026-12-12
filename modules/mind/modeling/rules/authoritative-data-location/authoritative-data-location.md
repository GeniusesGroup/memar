# Authoritative Data Location
A rule held for [Modeling](../../modeling.md), for locating the authoritative data of each concern in one model.

## The rule
- **Within one model, give each concern exactly one authoritative location for the data whose truth that concern owns and enforces.** The memory in which the data is held is part of how that concern's identity and lifecycle are realized; realizing one boundary twice creates two boundaries.
- **Treat a copy held elsewhere as a derived copy, never as a second authority.** If it has no defined re-derivation path, it is not a copy but a second, diverging original.
- **Do not confuse another organization's model of the same concept with a derived copy.** That organization is authoritative at its own level; what crosses the boundary is that counterpart's model, whose Types are declared in its own right ([Type → Type vs Implementation Type](../../../../math/type/type.md#type-vs-implementation-type)).
- **Distinguish one concern's data split across locations from a faster retention tier that stands in front of an authoritative location.** The latter is a derived copy and must not be treated as an independent authority.
- **Do not name products, technologies, or storage tiers as part of this modeling rule.** Which implementation realizes the locations is an implementation-phase concern.

## Why it exists
The rule prevents two recurring violations: one concern's authoritative data split across multiple locations, and a faster retention tier treated as infrastructure rather than as the derived copy it is. Copying a concern's data without a defined derivation path makes a second original that can diverge. Retention and reclamation protocols own the wider treatment of those concepts; modeling states the boundary and records the relevant question.
