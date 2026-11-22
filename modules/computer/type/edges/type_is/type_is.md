# Type is
This record is stored under that Type.

## Model
- `(node)-[:type_is]->(type)` — near end is any retained subject's [`Identifier`](../../../../identity/identifier/identifier.md)
- `(type)-[:classifies]->(node)`

Relation TypeUUIDs: [`Label_Type_Is`](../../labels/type_is.py) / [`Label_Classifies`](../../labels/classifies.py); Khayyam [`protocol/relation.kh`](protocol/relation.kh). Write: [`Type_Put_Type_Is`](../../services/put-type-is/protocol/put-type-is.kh).

## Policies (rules)
- The relation is defined once, on Type. [A relation several domains need is defined once](../../../../knowledge/modeling/modeling.md#a-relation-several-domains-need-is-defined-once). Every domain that retains a node may need to say under which Type that node was written; Type is the far end and the subject of typing attachment. Copying the relation into each domain would be several edges for one concern. One home only — not a second copy under Thing.
- The near end is `Identifier` (every `<Subject>_Identifier` composes it).
- Type owns the relation and the write. The domain owns the rule for when its own records may take it. The edge does not say what the node is as a domain concept; it says which Type defines how it is stored.
