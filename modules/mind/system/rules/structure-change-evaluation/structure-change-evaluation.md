# Structure Change Evaluation
A rule held for [System](../../system.md), for evaluating a proposed change to a System's Structure.

## The rule
- **Evaluate each structural change through both the capabilities and the constraints it introduces or changes.** Do not assess only the capability added or only the constraint removed.
- **For every capability change, identify the limitations and conditions it adds or changes.** For every constraint change, identify the capability that the constraint enables or removes.
- **Do not confuse the arrangement of parts with Structure.** Component layout, module hierarchy, and dependency graph are composition concerns. They may determine what a System can do and cannot do, but they are not themselves its Structure.
- **Describe Structure in relation to behavior and implementation.** A static description of fields or storage layout does not by itself state a System's capabilities, constraints, or behavior.
- **Treat repeated observations of Process as evidence about Structure.** If the stated limits differ from the enforced limits observed in Process, revise the Structure claim rather than assuming the mismatch is another kind of Process.

## Why it exists
Capabilities and constraints are inseparable aspects of Structure. No shared mutable state, for example, forbids one kind of interaction while enabling thread safety; a central kitchen removes private cooking while enabling economy of scale, quality control, and operational efficiency. A structural proposal that counts only the capability gained or the limitation removed misses the other side. The arrangement of parts can affect Structure, but conflating the two treats a description of composition as though it described capabilities and constraints.
