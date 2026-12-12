# Behavior and Structure Co-Discovery
A rule held for [Modeling](../../modeling.md), for examining structural candidates and behavioral consequences together.

## The rule
- **Do not separate structure and behavior into strictly sequential modeling phases.** They can surface together in the same conversation or graph-editing session; do not suppress structural thinking until a declared behavior phase is complete.
- **Do not treat a proposed structure as settled before its behavioral implications have been questioned.** As soon as a node or edge is proposed, examine its consequences for what the System does.
- **Examine what the candidate means for responses to failure, concurrent operations, inconsistent states, delays communicated to users, and rules enforced across temporal boundaries where those conditions apply.** Use the formal [Process](../../../../process/process.md) treatment rather than assuming ordinary notions of failure, retry, concurrency, recovery, rollback, or locking.
- **Revisit structure in light of behavior and behavior in light of structure throughout modeling.** Do not defer behavioral questions to a later pass.
- **When special cases, exceptions, coordination rules, translation layers, synchronization mechanisms, or procedural workarounds accumulate, re-examine responsibilities, boundaries, and relationships in the model before adding implementation complexity.** Such complexity can signal a modeling defect rather than a sophisticated domain requirement.

## Why it exists
Stakeholders often articulate entities, fields, and data relationships before they articulate behavior. Behaviors may only surface through careful, repeated questioning. A retry mechanism can degrade user experience; an error message can expose internal failures; a validation step can be placed at the wrong point in a workflow. These failures may originate from a structure being allowed to calcify before its behavioral implications were questioned. A model that captures structure and behavior together tends to reveal appropriate structures; one produced without equal attention to behavioral expectations can require expensive correction once implementation exposes the gaps. This practice is consistent with behavior-driven development and event-storming, while Memar treats co-discovery as continuous rather than as a separate phase.
