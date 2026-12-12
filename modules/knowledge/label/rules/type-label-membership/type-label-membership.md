# A Type Exposes Its Labels Through the Label Observer
A rule held for [Label](../../label.md), for a Type contract that lets callers obtain the Labels attached to its own identity. The canonical observer and collection remain Label's; the Type composes them rather than redeclaring them.

## The claim it applies
The Label Explanation distinguishes descriptive Details from typed Label membership and says that the membership of a content, including a Type, can be obtained from that content. This Rule states how a Type contract makes that membership available without making the graph the only possible home of the fact or creating a second competing Label set.

## The rule
- **When a Type's contract must expose the Labels attached to its own identity, import and compose Label's existing Observer_Labels.** The observer is declared in [labels.observers.kh](../../protocol/labels.observers.kh); its GetLabels method returns Label's [Labels collection](../../protocol/labels.kh). Do not redeclare GetLabels, define a Language-specific Label collection, or create a wrapper Type for Label.
- **Treat Details and Labels as different parts of a Type's surface.** Details methods return human-readable descriptive values such as Overview or Summary. GetLabels returns identified Label values as a typed collection. Do not encode Label membership in Details text, repeat it in a Markdown catalog, or parse labels back out of a description.
- **Make one source authoritative for the Label membership of a Type identity.** A Type realization may state its Labels with its own authoritative type information, or it may obtain them through Label's attachment store and services. GetLabels must return the Labels from that authoritative source. Do not maintain independent lists in the Type and in the Label graph.
- **Represent the same membership consistently in the generic Label relation when graph queries use it.** For a Type identifier, the edge (type)-[:label]->(label) expresses the same membership that GetLabels returns. The graph may be the authority when the Type observer reads that relation, or it may be a query projection of Type-owned membership; in either arrangement, one is authoritative and the other is derived or reads through the same source. They must not be two independently edited assertions.
- **Reflect completed Label mutations through the observer.** When a mutable Label set is changed through Label-owned attachment operations, a subsequent GetLabels returns the committed set for that Type identity, including additions and excluding removals, subject to the applicable Label policy. The observer remains a query; it does not introduce a second mutation API.
- **Compose the observer only where a consumer needs Type-level Label visibility.** This Rule does not require every Type to expose Labels, change a Type's identity, make a Label an intrinsic structural field, or require its Labels to be stored in a graph.
- **For an abstraction without a realization, declare the observer capability but do not claim a concrete Label set.** The realization or authoritative source supplies the values; the abstraction states the contract those values must satisfy.

## Why it exists
A Type's Details tell a person what the Type means in readable text; a Label set gives a consumer identified, composable classifications. Treating the second as prose loses identity and forces consumers to interpret strings. Putting all membership only in a graph makes a Type unable to state or expose its own metadata contract, while separately storing a list on the Type and in the graph allows the two accounts to diverge. One Label-owned observer and collection let a Type make its Labels available, and one authority for each membership keeps direct observation and graph queries in agreement.

## Limits
- This Rule does not define the meaning or admissibility of a domain Label. Its owning Label declaration supplies that meaning, and the Label module owns generic attachment policy.
- It does not change the generic Label edge, require a graph database, or choose a storage technology.
- It does not claim that every abstract Type has a runtime value or a concrete Label set before realization.
- It does not replace Type's Details protocol or make human-readable Details a second Label registry.
