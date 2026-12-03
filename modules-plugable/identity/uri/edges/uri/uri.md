# URI

## Model
A URI node is identified by URI_Identifier and carries exactly one value through the Text-domain URI edge:

- (uri:URI_Identifier)-[:uri]->(text:Text)

The Text value has type URI and must satisfy the URI syntax contract. Text storage, identity, and localization stay with the Text domain.

## Policy
A spelling has one URI node identity. Registration reuses the existing identity for the same spelling and never changes its text in place. A URI node does not contain a Content or other subject Identifier. Any relation from a subject to a URI node is owned by that subject's domain.
