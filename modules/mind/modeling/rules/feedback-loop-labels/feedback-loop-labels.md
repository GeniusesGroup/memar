# Feedback-Loop Labels
A rule held for [Modeling](../../modeling.md), for classifying a modeled causal path.

## The rule
- **Apply Open-Loop Model or Closed-Loop Model first to a stated modeled path, with its declared boundary, variables, and time horizon.**
- **Use Closed-Loop Model when the represented result returns through causal relationships to affect a later input, decision, or state in that path's scope; use Open-Loop Model when that return path is absent from the stated scope.**
- **Apply either label to a whole model only when the stated scope explicitly covers all relevant modeled paths.**
- **Do not infer environmental openness or closure from a feedback-loop label, or infer loop closure from System openness.** System Dynamics use of “closed system” for a model without exogenous-variable influence is also distinct from whether a causal path returns to affect an earlier variable.
- **State when a model contains both feedback loops and paths without feedback; do not force one label onto the entire model without naming the classification scope.**

## Why it exists
A closed causal path and exchange across a System boundary are different relations. A model may also include several paths with different feedback structures, or omit a feedback relation that exists in its subject.
