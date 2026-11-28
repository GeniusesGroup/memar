# AI

[`ai.md`](ai.md) defines domain ownership and indexes the code model.

## Protocols

- [`AI_Model_Artifact`](protocol/model-artifact.kh) is a Content identity associated with its stable model-family User.
- [`AI_Corpus_Model`](protocol/corpus-model.kh) and [`AI_Executive_Model`](protocol/executive-model.kh) are separately composable model roles.
- [`AI_Corpus_Preparation`](protocol/corpus-preparation.kh) is derived Content with source provenance; [`AI_Corpus_Model_Training`](protocol/corpus-model-training.kh) links it to the resulting corpus model.
- [`AI_Model_State`](protocol/model-state.kh) identifies model-produced runtime state with its model provenance.
- The optional [corpus-query service](../../../modules-plugable/knowledge/ai/corpus-query/services/query-corpus/protocol/query-corpus.kh) composes the corpus model and executive model in one explicit request contract.
