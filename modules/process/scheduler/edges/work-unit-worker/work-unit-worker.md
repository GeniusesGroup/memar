# Work Unit Worker

An execution connects a work unit to the worker retaining access during one dispatch. Each dispatch has a distinct edge. The end and outcome are absent until release is confirmed. A late or duplicate completion cannot end a later interval. Uncertain access remains live.

The scheduler owns the interval facts. A graph realization retains each ended edge with its own identifier when historical graph queries are required. The graph binds the endpoints to their existing identities.
