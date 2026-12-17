# Sign

## Semantic relations

A `Sign_Sense` identifies one distinguishable interpretation of a Sign under a Convention. The identifier distinguishes senses even when the Sign and Convention are the same. For example, “book” can evoke a volume, an accounting record, or the act of reserving. A grammatical category such as noun can itself be represented by a Sign; its assignment to a use is governed by a Convention. A language whose Signs each have one intended concept need not introduce separate senses.

The semantic relation contracts connect Signs or Sign Senses within or across languages. A `Sign_Synonymy_Relation` asserts contextual sameness of meaning, without asserting identity or substitutability in every context. A `Sign_Antonymy_Relation` asserts a conventional opposition. Both are symmetric within the stated scope. A `Sign_Broader_Relation` runs from the narrower meaning to the broader meaning. A `Sign_Part_Of_Relation` runs from the part to the whole. These relations do not imply each other, and no general transitivity is assumed for all variants.

The relation's Convention states its criterion and scope. GetSemanticWeight returns a value and a presence flag. An absent value differs from zero. Compare weights only under compatible criteria and scales, for example to rank synonyms of one Sign under the same Convention. A weight has no universal interpretation as probability, confidence or neural connection coefficient. Further predicates can be added when their criteria and direction are known.

The semantic predicate identifier names the predicate being asserted. The synonymy, antonymy, broader and part-of contracts have distinct predicate identities even when their method signatures coincide. A relation must report the identifier of its asserted predicate. Structural satisfaction alone does not establish that predicate.

`Sign` and `Sign_Sense` both compose `Graph_Node`. A graph slice supplies the source, target and edge. For a semantic relation its endpoints must be Signs or Sign Senses, and its edge must carry the semantic relation role. Node identifiers are unique within a Graph. A sense is needed when a particular interpretation must be distinguished.

An identified use is a `Sign_Occurrence`. Repeated uses retain distinct occurrence identities even when they refer to the same Sign and sense. A Language Expression contains occurrences and relates them under Conventions. In «همه امید ما به امید حکایتی هست» the two uses of «امید» can be evaluated independently in their respective positions. Carrier coordinates remain with the carrier, and transient recognition results need not allocate an identified occurrence.

`Sign_Occurrence_Interpretation` relates an occurrence to a sense under a Convention. The occurrence and sense must identify the same Sign. Several candidate interpretations can coexist while context remains ambiguous. Accepting an interpretation is a separate claim from recognizing the Sign, and evidence can be evaluated for each occurrence independently.

For a profile in which each Sign has one meaning, a separate sense is unnecessary. For an ambiguous Sign such as “book”, two interpretations of one occurrence can be recorded under their respective Conventions. A direct optional sense on the occurrence would select at most one interpretation without identifying its context. The interpretation relation carries that context and permits alternatives.

### Graph identity

`Sign` and `Sign_Sense` compose `Graph_Node`, which includes `Type` and the graph-node identifier observer. When the same retained subject serves as the node, its domain and graph-node identifier contracts expose the same identity value. Each remains typed by its own identifier abstraction. A separate node representing that subject has its own identity and requires an explicit association. Node identifiers must be unique within each graph.

The semantic relations record predicates and optional weights under a Convention. A learned vector or neural coefficient can be derived from these records for candidate retrieval or prediction. The graph retains the asserted relations and their identities. A prediction requires independent evaluation before it is accepted as a new assertion.

A Sign is a distinguishable unit used under a Language's conventions. Its identity can be shared across expressions and can have several realizations. A Language associates its Signs through `Language_Has_Sign`.

`Equivalence` compares Sign identities. Different Signs can have similar realizations or meanings. Failure to compare returns an error.

A character, pixel region, sound interval or gesture can provide evidence of an occurrence under a Convention. Its coordinates belong to the carrier's contract.
