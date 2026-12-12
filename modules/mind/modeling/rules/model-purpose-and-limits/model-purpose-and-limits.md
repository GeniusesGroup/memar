# Model Purpose and Limits
A rule held for [Modeling](../../modeling.md), applying whenever a model is constructed, read, evaluated, or used to support a decision.

## The rule
- **Name the Model's subject and its intended purpose.** The subject may be a System, an aspect of a System, a phenomenon, an observed relation, a proposed design, or another aspect of reality.
- **Select what the Model preserves by that purpose.** Preserve information relevant to the stated purpose and make the omissions explicit; do not treat completeness as the objective independent of purpose.
- **State the model's semantics in a form that can be examined.** A medium may carry a model, but the medium alone does not state the semantics. A natural-language description of a business process, for example, reports its Types; it is not a substitute for stating them.
- **Treat the Model as a selective representation, never as the reality it represents or as a complete account of its subject.** Make the limits and deliberate omissions available to those who use the Model.
- **Judge adequacy relative to the stated purpose, subject, viewpoint, and intended use.** Resemblance alone does not establish adequacy.
- **Keep the obligation independent of the medium.** Equations, diagrams, natural-language accounts, physical models, and computational models are all possible media; the medium does not determine whether its subject is a System or whether the obligations above have been met.

The medium does not decide the truth of the model's claim. For example, an economic model can fail when real behavior departs from its assumptions; a software architecture diagram can fail to describe runtime behavior; and a data model can fail to anticipate real properties of represented entities. The same check applies in each case: identify the subject and purpose, then identify what the representation preserves and omits.

## Why it exists
Every model is selective, so readers need to know what question the model is meant to answer and what information it leaves outside that answer. Without an explicit purpose and account of omissions, a representation can be mistaken for an exhaustive description and used beyond the viewpoint for which its selections are adequate. This treatment is grounded in the System document and systems-modelling literature, which describes models as selective representations rather than their subjects ([Open University, Systems Modelling](https://www.open.edu/openlearn/science-maths-technology/systems-modelling/content-section-1/?printable=1)); Box and Draper's “Empirical Model-Building and Response Surfaces” (1987) is another accessible treatment of model limitations.
