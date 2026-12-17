# Work Assignment Record

A scheduler-owned record of one assignment from a work unit to a worker. Each unit and worker can participate in many records. A record begins at claim and ends only on confirmed release. Its outcome is absent until known. Indeterminate access retains ownership. History survives optional observation and is subject to the scheduler's retention policy.

## Model

Work_Unit → Worker, one record per claim

The edge refers to the endpoint identities and never writes scheduler history into a foreign identity node.
