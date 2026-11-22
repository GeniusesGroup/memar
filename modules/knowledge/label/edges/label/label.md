# Label

## Model

- `(thing)-[:label]->(label)`
- reverse: `(label)-[:label_of]->(thing)`

The far end is the label's own vertex (its identifier). A Status-kind value is the same edge: `(thing)-[:label]->(queued)` with `(queued)-[:label]->(Status)` on the definition ([Label → A name is one label](../../label.md#a-name-is-one-label)). Relation TypeUUIDs are the declared labels [`Label_Label`](../../labels/Label.py) and [`Label_Label_Of`](../../labels/label_of.py); Khayyam [`protocol/relation.kh`](protocol/relation.kh); realization [`relation.py`](relation.py). Graph attach: [`graph_label_ops.py`](../../../../../modules-plugable/knowledge/label/services/graph_label_ops.py). No other domain restates this relation.

## Policies (rules)

- Who may attach or withdraw, and what an attachment triggers, must be stated for the label (or a default the Label module owns). A bare `(thing)-[:label]` without that contract does not exist ([Modules → Placement](../../../../modules.md#placement)).
- Meta-labels that classify a word (`Status`, …) sit on the label's definition, never as intrinsic marks on every record that took the word.

## Placement

- **Label owns attachment.** Registries and domain `labels/` folders declare words; they cite this edge and add none ([thing labels](../../../../../modules-plugable/knowledge/thing-labels/thing-labels.md), [law labels](../../../../../modules-plugable/rights/law/labels/labels.md), …).
- The former loop spelling `(thing)-[:label]->(---)` under `edges-loop/label/` is retired; that folder points here.
