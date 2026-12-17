# Work Unit Request

A reference from an invocation to its request. Each invocation has at most one request; a request can be used by multiple invocations. When both views describe the same retained subject, they reuse the same identity value and no reference edge is stored.

## Model

Work_Unit → Request

The edge refers to the endpoint identities and never writes scheduler history into a foreign identity node.
