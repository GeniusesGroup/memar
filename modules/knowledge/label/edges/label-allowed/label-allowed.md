# Label allowed

## Model

- `(label)-[:label_allowed_in]->(subject)`
- `(subject)-[:allowed_label_is]->(label)`

The subject may be a content or a module. The relation identifiers are in [`relation.py`](relation.py); the read of the reverse side is in [Label_Accepted](../../../../../modules-plugable/knowledge/label/services/accepted-labels/protocol/accepted-labels.kh). A missing side is an empty set, not an unavailable graph.

## Source

> Source: `modules/knowledge/label/edges/label-allowed/protocol/data_model.kh` (in code).
