# Responsibility Coherence
A rule held for [System](../../system.md), for deciding whether a part has a coherent Responsibility relative to a stated concern.

## The rule
A Responsibility is not established by declaration. Asserting that a part "has a coherent responsibility" makes no claim that can be checked, in the same way that asserting a module "has high cohesion" makes no claim that can be checked unless it also says cohesive *for whom*, and *with respect to what future change*.

What can be checked is narrower: whether the part has an independent behavioral boundary and lifecycle — whether it can change, be replaced, extended, or reasoned about without requiring an unrelated part to change with it for reasons unrelated to the stated concern against which that part's responsibility is evaluated.

This is rarely settled in one step. A part is typically proposed first — a field placed inside a larger concept because that is the simplest way to record it — and only afterward examined: does this field's validation, versioning, or meaning change for reasons unconnected to the concept currently holding it? If so, the model is revised, and the revision is itself re-examined. Establishing a coherent Responsibility is therefore a cycle of proposing a boundary and then observing whether it holds, not a single upfront decision that a sufficiently careful modeler could get right on the first attempt.

Evaluate coherence against a stated concern — what is expected to vary independently, for whom, and under which future change. Two observers may reasonably disagree about whether a given Responsibility is coherent, because they may be reasoning against different concerns. This does not make the judgment arbitrary. "This boundary serves this concern" is a claim that evidence can support or contradict; "this part feels cohesive" resists being shown wrong precisely because it names no concern to check it against.

Domain-imposed coupling is not itself a fault, and no count of contained responsibilities decides the question: a Module that intentionally holds several tightly coupled responsibilities is coherent when none of them changes for a reason unrelated to the stated concern, and the evaluation is stated against the concern — what is expected to vary, for whom — rather than against the Module.

## Why it exists
A declaration of responsibility or cohesion without a named concern, audience, and expected future change cannot be tested. The point of the rule is not to force every concept into the smallest possible part; it is to make the boundary claim answerable to the variation it is meant to accommodate. See [Modeling → Domain Decomposition over Aggregate-Root Modeling](../../../modeling/modeling.md#domain-decomposition-over-aggregate-root-modeling) for the `username` example of a field first placed inside `User` and later found, on observation, to have independent validation, versioning, and lifecycle of its own.
