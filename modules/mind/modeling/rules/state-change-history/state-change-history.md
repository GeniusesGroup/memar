# State Change History
A rule held for [Modeling](../../modeling.md), for preserving the facts needed to reconstruct a concern's state over time.

## The rule
- **Model a concern's state changes with the expectation that its history may need to be queried, not only its current state.** A current field value, snapshot, or read-optimized view is a projection; distinguish it from the actual sequence of facts that occurred.
- **Distinguish inherently time-series data from a value that is not inherently a time series but changes over time.** A sequence of sensor position readings can each be meaningful without replacing a prior reading. A changing username is not inherently time-series data, yet overwriting it may discard the previous value and the fact and time of the change.
- **Before overwriting, ask whether the replaced value is Acquired Data that the model cannot derive again from what it still holds.** If the overwritten fact cannot be recomputed, preserve the change as an event or another new fact that keeps the prior fact and time answerable. If the value is derived from retained authoritative facts and can be recomputed, replacing that projection does not discard the source fact.
- **Record a correction or reversal as a new fact that refers to the effect it corrects.** Do not delete or rewrite the earlier history. Derive realized state from the actual history, including corrections.
- **Do not infer that this modeling requirement mandates Event Sourcing, CQRS, append-only storage, a particular storage engine, or a particular persistence strategy.** Decide implementation and indexing separately from the modeling fact that history exists and may need to be queried.

## Why it exists
The current state alone cannot answer ordinary historical questions such as who held the username `omid` before the current holder and when the change happened. A destructive update would discard both the prior value and the fact that a change occurred. Preserving the source observations and their derivations also allows recalculation with another time window, smoothing method, or correction for sensor error. The model must preserve the facts before an implementation chooses a convenient projection or storage mechanism; how a storage engine indexes event history remains an implementation concern.
