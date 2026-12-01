# Graph

## Current boundary
The mathematical contract lives in [core Graph](../../../modules/math/graph/protocol/graph.kh), including graph, node, and edge identities and operations. This pluggable package carries a private Python migration realization for existing relation-side records. Its design notes below describe that realization. Core Graph includes direct membership and one-hop adjacency operations, including a typed visitor over outgoing Edge records. Higher-level pattern matching, path traversal, and expansion remain separate Services when a caller and their request/response semantics are settled.

In discrete mathematics, particularly in graph theory, a [graph](https://en.wikipedia.org/wiki/Graph_(discrete_mathematics)) is a structure consisting of a set of objects where some pairs of the objects are in some sense "related". The objects are represented by abstractions called vertices (also called nodes or points) and each of the related pairs of vertices is called an edge (also called link or line). Typically, a graph is depicted in diagrammatic form as a set of dots or circles for the vertices, joined by lines or curves for the edges.

Graphs are the basic subject studied by graph theory. The word "graph" was first used in this sense by J. J. Sylvester in 1878 due to a direct relation between mathematics and chemical structure (what he called a chemico-graphical image).

## Edge types
- The edges may be directed or undirected. For example, if the vertices represent people at a party, and there is an edge between two people if they shake hands, then this graph is undirected because any person A can shake hands with a person B only if B also shakes hands with A. In contrast, if an edge from a person A to a person B means that A owes money to B, then this graph is directed, because owing money is not necessarily reciprocated.
- [Loop](https://en.wikipedia.org/wiki/Loop_(graph_theory)) are edges that join a vertex to itself.
- Shortcut (or derived) edge is just short traversal for two or more edges. [See this example](https://viewer.diagrams.net/?tags=%7B%7D&lightbox=1&highlight=0000ff&edit=_blank&layers=1&nav=1&dark=auto#R%3Cmxfile%3E%3Cdiagram%20name%3D%22Page-1%22%20id%3D%226abjo-P3crBYfIIGHI3R%22%3E7VrbcuI4EP0aqnYfSEk2BvPIJZetyexODXuZ7EtK2AJ7IyyPbALM169kSfiGASd2kknlyVKr1RLdfY5bMh1zstpeMxR6n6mLSccA7rZjTjuGAUFvwB9CspOSPgRSsGS%2Bq5RSwcz%2FgfVMJV37Lo5yijGlJPbDvNChQYCdOCdDjNFNXm1BSX7VEC1xSTBzEClL%2F%2FHd2JNS2xik8hvsLz29MuwP5cgKaWX1SyIPuXSTEZmXHXPCKI1la7WdYCKcp%2F0i511VjO43xnAQnzPBtv%2B%2BmY%2F%2FfFzcT9xPn766bHv3b9eUVrBb8kJqVokiumYOPmJL68U77Txhdqa6lMUeXdIAkctUOmZ0HbhY7BDwXqpzS2nIhZAL%2F8NxvFOJgdYx5SIvXhE1ird%2B%2FE1Mv7BU704ZE%2B3pNtvZ6U4Qs923bOcutSC66bSkp%2Bep9ENsieMjfjCk3iMia%2BWHjtEnfMbY9R9zDup%2FX4vojx1KKOuYIz7IlvNfoM2za8I7cAh0A%2F6abADMkfOwTLzWLc3SuvJpADVlQYO4u0Arn%2Byk9oQGESUoknp8G2jFnT1Wm5nwOPuY8ZHf8aY4KKesaECjEIls2C8QJRES5mEv3MoB4ge46yl4JENDPbTx%2FBh3lRExFDJprb9fqb9Uz8R3XDU45byOYdrzYW942JLjYeeB55oyyJEibebX4eIkTFpqaDhdY7rCPB2EuzFBsf%2BYh4yivC64MGBP5QBS7LPcz92b%2B0J9DrBUhS4WEU%2BrDIJ5I7NqKkpwXQPjsPdeQK7bT4U4bBvglUn6ehisBNoRKjEsSy6i6EcxSRU0xdrn8JohHJVQk9lXDcs6bJrvd3WvAHu%2F4EZSdMrVSqDNY%2FkJqDXNgS1lqlR5UxiuRmwGiYTwskhENwn6TMZ8uuGVWR5PKAplrbTwtwKX41JCszU3KoWYxXibWbLsWC9TANmq2tlkiiWQc7UJQM7NvT6odnTOj3WdNmiQ94y3U9zokRPMtye7RosbWLu4%2BahYzvdIW8SrPW2YmoF7gzOId76ry7vPrKEapwDjhXmTU2XcEm9aMM%2BbJmyLN633Ui8%2Bnzcbqhg%2FWLNN1rSg3K5%2BVlaVtXmzt6fLtHGSN2sXqy2QZjJ1xBjaZRRCUa5GB%2BpXXZnZeYbpg8KNUkG%2FB%2Bxj%2Brwhd9BoJdx%2Fn0XdmcfZdoq6%2BjdWH%2FR0vkdArqRrjpx0rZhtVJPTz0pKlpUnJWNwnJT65vP0TesFSGzYIInZr0FiTWTC6dAVbwYkkalZLVyyqOXUtyQ01w4F5egcC2shFLdojknhIEH8ZcDbDrfHOc4ci9OC7yAyUgMr33VlpDBnNLUTESsFF27cGnes6aEzSG0iMTV%2FZBqnPzeYiuf3z8Pc8xV%2FX%2BMo%2Fo2vDx4wDkUQEgZNOAl8YTTkv736oHnmWerY5R64ADY4Pxvbv82zX%2FhUqmLQ0sHUKMAWWm0dTKHR5Mn0dY6mT%2Fz2KEBxpYqn6Q0mj1jwhRpQq0Go%2BhMJ1amLF2i95wL9y0AtAiKCvcZ7GiibPrPGtCt56in3ZPo%2Ba%2F9sqKYydZWWaRw2%2FccmqH%2FSe8rHRNuy3hB1wUb%2FMfBTf01MQdrS4Uu8K12f5RI2%2BTmZZDyQ04fONF312mj1TuT5XxSvbkfX15fT%2B9HsfvZl9Pk0vMK3cMkMj0Cglff5X5GgnlZe5tB6qVtmaJ3jteRCPeeeQ96LYkYfsH43BTQQbl74hBRENeruHMscqKhcge3kth%2FwHyA27XEuctbiLJuwY5S7Q5FZOhYGCvOI4K3ClPKxu3aozXKo4aDwRaEQa%2BvYm6Yi1ryb%2FoVNvmTSPwKal%2F8D%3C%2Fdiagram%3E%3C%2Fmxfile%3E)

## Relationship-distance queries: traversal vs precomputed edges
The recurring design question behind shortcut edges: answering "how is user A related to user B?" (LinkedIn-style friend-of-friend, friend-of-friend-of-friend) without traversing the social graph on every read. The resolved direction from the modeling discussion (2025-01-16):

- **Traversal (BFS/DFS) is always needed** to discover relations dynamically, but it is too expensive to run per read when the read is a user opening another user's page.
- **O(1) read time requires compute-and-store**: the distance/relation is precomputed and stored as a derived edge, paid for at write time (each new or removed relation invalidates and recomputes affected derived edges). There is no free lunch — the trade-off is write-time cost vs read-time cost, and for social-profile reads O(1) read wins.
- **Derived edges are caches, not truth**: a shortcut/derived edge (e.g. `connection_2nd`) must always be re-derivable from the authoritative base edges (`friendship`), must never become the source of truth, and is owned by the capability module that gives it meaning (shortcut edges are not separate modules; analytics that materialize derived knowledge is always pluggable).
- Degree labels are automatic (users cannot assign them); they are maintained by the system when the base relations change.

Algorithm inventory for the engine side (reference for implementers; the modeling decision above is independent of the choice): BFS (shortest path / degree discovery), DFS (reachability), incremental distance-update algorithms and dynamic all-pairs methods (Floyd-Warshall, Johnson) for write-time maintenance, distance matrices or key-value pair stores for precomputation (O(n^2) vs sparse), graph partitioning/clustering (Louvain, Girvan-Newman) for very large graphs, distance trees and metric-based indexing, and approximation approaches (sampling, ML-based link prediction) where exactness is not required.

## Graph theory
In mathematics and computer science, [graph theory](https://en.wikipedia.org/wiki/Graph_theory) is the study of graphs, which are mathematical structures used to model pairwise relations between objects. A graph in this context is made up of vertices (also called nodes or points) which are connected by edges (also called arcs, links, or lines). A distinction is made between undirected graphs, where edges link two vertices symmetrically, and directed graphs, where edges link two vertices asymmetrically. Graphs are one of the principal objects of study in discrete mathematics.

## Graph drawing
[Graph drawing](http://en.wikipedia.org/wiki/Graph_drawing) is an area of mathematics and computer science combining methods from geometric graph theory and information visualization to derive two-dimensional (or, sometimes, three-dimensional) depictions of graphs arising from applications such as social network analysis, cartography, linguistics, and bioinformatics.

A drawing of a graph or network diagram is a pictorial representation of the vertices and edges of a graph. This drawing should not be confused with the graph itself: very different layouts can correspond to the same graph. In the abstract, all that matters is which pairs of vertices are connected by edges. In the concrete, however, the arrangement of these vertices and edges within a drawing affects its understandability, usability, fabrication cost, and aesthetics. The problem gets worse if the graph changes over time by adding and deleting edges (dynamic graph drawing) and the goal is to preserve the user's mental map.

## Existing memory realization
The mathematical `Graph` abstraction in [`modules/math/graph/protocol/graph.kh`](../../../modules/math/graph/protocol/graph.kh) owns graph identity, nodes, edges, and general graph operations. The Python code in this plugin is the legacy runtime used by existing callers and stored relation-side records. Its graph-local key framing prefixes the selected Graph_Identifier to local bytes so multiple graphs can share one lower memory module. Filesystem adapters map this representation at their own boundary.

The current relation-side runtime stores Edge identity in its own side representation. Migrating it to the core contract assigns and preserves each independent `Graph_Edge_Identifier`, alongside Graph and Node identities. Core mutations and typed fields are defined once by the Graph contract; any capability beyond those operations has its own Service, Request, and Response.

### Existing runtime implementation retained during migration
The refusal, typed-field, layout, multiplicity, and operation descriptions in this section describe the current Python migration runtime. Core Graph behavior is stated in `modules/math/graph/protocol/`. The Python equivalents of side, pattern, layout, and layout-value shapes remain private to the migration runtime. The mathematical contract and any future caller-facing query Services are stated separately from these backend forms.

### Legacy relation-side format refusals
The retained Python runtime validates its legacy relation-side representation. These observations describe only that implementation, not the mathematical Graph contract:

1. Relation keys are complete Type_Identifier values, never English relation names. The runtime accepts a 16-octet identifier value or its supported readable spelling; it does not decide what a relation means or whether a domain has declared that Type.
2. Structural side keys are Type_Identifier spellings. Their identifiers are declared once in [`side_structural.py`](side_structural.py); English spellings are not storage keys.
3. Existing legacy edge fields are JSON maps keyed by Type_Identifier spelling. Typed persistence is a separate path in [`typed_fields.py`](typed_fields.py); it keeps legacy maps readable and treats each typed Fields element as a runtime Variable.
4. A legacy vertex body may contain relation-side records and other record parts. Graph does not define domain object schemas or filesystem path semantics.
5. The legacy runtime accepts identifier values as pointers; prose is not an identifier.

### Legacy side fields
Legacy side values remain JSON maps. The current typed side persistence is an older JSON array format: a Variable declaration's Type_Identifier, a separate Variable_Identifier, a parent/value Type_Identifier, the selected format, and base64-encoded Codec output. The target Type-level Variable model removes the second Type identity: the Variable Type_Identifier identifies both the declared member concept and the instance's Type; its parent Type supplies inherited structure and behavior without replacing that identity. The runtime Variable_Identifier remains a separate identity owned by Memory/Reference. The Graph Store persists and returns bytes without interpreting either identity. A storage migration must preserve the old decoder until stored payloads and callers have migrated; retaining the old format is compatibility, not a second current semantic model.

In the target model, the Variable Type_Identifier selects the Type definition and the Codec/format for its value representation. `Types.GetByID` resolves that Type definition; it constructs neither an instance nor a runtime reference. Decode creates or receives an instance of the Variable Type, decodes the bytes according to that Type's codec contract, and lets the caller's Memory/Reference realization associate the instance with its independent runtime reference identity. Graph treats those realization callbacks as opaque. A Variable Type may inherit its representation contract from a parent Type while retaining its own Type identity; no second `GetDeclaredValueTypeIdentifier` identity is needed. Each Type may have multiple formats. Existing raw JSON maps remain readable through the legacy path; legacy ordering and predicates continue to interpret only those legacy JSON values.

The Field domain owns the shared `Fields` views; the definition-time view groups Variable Type identities, and the runtime view groups references to instances of those Types. Graph uses the runtime view without defining a second Field value abstraction. This adapter intentionally does not interpret domain meanings or English names. The relation-owning domain declares its Variable Types and their semantics; Graph addresses their Type_Identifiers without owning those declarations.

#### Typed side predicates in the retained implementation
An alternative is to leave side values unevaluated and let a domain service interpret them. This adapter also offers type-general predicates for queries that benefit from filtering while traversing stored sides. That choice is optional adapter behavior; it does not place domain schemas or storage layout in the mathematical Graph contract.

### What this adapter does vs what a medium adapter does
Responsibilities that must not be collapsed:

1. **Side fields** — legacy stored payloads are maps keyed by Type_Identifier spelling. Legacy entries hold JSON values; the target typed format is an ordered array of records carrying a Variable Type_Identifier, a runtime reference identifier, and format-tagged Codec bytes. Multiple records may carry the same Type_Identifier while retaining distinct reference identifiers. Legacy query ordering and predicates operate on legacy JSON values. Target typed values are reconstructed by resolving the Variable Type, applying its (possibly inherited) Codec contract, and composing the caller's runtime-reference realization. The old two-Type payload remains a compatibility input during data migration. This adapter does not embed domain schemas or English keys.
2. **Legacy layout-value framing** — the existing Python implementation packs compact-adjacency and per-edge state for its relation-side representation. That helper is [`layout_value.py`](layout_value.py) beside this realization, not a Type format codec and not a service. In the target model, the Variable Type owns the value meaning and Codec contract; the same Type identity names the schema member; the runtime-reference realization associates a fresh Memory/Reference identity with the decoded Type instance. Backend layout belongs to this realization.
3. **Medium adapters** map this Store's addresses and value-bytes onto a lower medium. They do not decide what a Type_Identifier means. This legacy relation-side runtime is developed against the memory contract without fixing which medium holds the bytes; it declares the lower capabilities its selected layouts require.
4. **Presentation / display** — formatting Graph or store answers (sides, parts) as JSON, YAML, or other text **for a human or agent to read** is not storage and not Path encoding. It consumes structured service responses and formats them for people. It must not invent dump wrappers (`domains`, `placements`, sibling `relation` / `reverse` metadata) that pretend to be a medium body schema, and it is not a bind-time family of graph-json storage codecs. That formatting is owned by [Memory Display](../../../modules-plugable/computer/memory/display/display.md), a separate presentation capability. [Memory View](../../../modules-plugable/computer/memory/view/view.md) remains the record-folder builder for an editor and is not this path. Until Display is realized, callers print structured service answers without inventing a second on-disk shape.

## Legacy runtime layouts for many edges of one relation
A stored vertex may have **many relation sides of one type**, added over time. This adapter offers more than one layout; **the consumer chooses** which fits its degree, append pattern and read shape. This adapter states the costs; it does not pick a layout for the domain.

What is **searched by** (the relation) is part of the address key; what is only shown (far vertex, edge fields) is in the value — the same rule ownership already binds for edges generally ([Ownership → Contributor relations](../../../modules/rights/ownership/ownership.md#contributor-relations)).

### Compact adjacency
One address per `(vertex, relation)` (and the reverse relation on the far vertex). The value holds **all** current sides of that relation from that vertex.

- **Retrieve** every side: one `get` of that address (cost grows with the value size, not with the store).
- **Add** a side: read the value, append, `batch` under the prior token (compare-and-swap on the whole adjacency). Reverse side in the same `batch`.
- **Fits** low-to-medium degree and infrequent appends.
- **Breaks** when the value or CAS contention grows with degree (the old sketch’s “millions of followers” case).

### Per-edge keys
One address per edge instance. Keys are ordered so that all edges of `(vertex, relation)` share a **listable prefix**; each value holds one side’s fields (and names the far vertex when it is not already in the key).

- **Retrieve** sides: `list` (paged) over that prefix — bounded neighbours without loading every side into one value.
- **Add** a side: write one new key (+ reverse) in one `batch`; no rewrite of a giant adjacency.
- **Fits** high degree and append-heavy relations.
- **Needs** variable-length, prefix-ordered keys — the [Key-Value](../../../modules-plugable/computer/memory/key_value/key_value.md) layout — not a per-domain encoding.

### Choosing
| Prefer compact adjacency when… | Prefer per-edge keys when… |
| --- | --- |
| Degree stays small enough for one value and one CAS | Degree is large or unbounded |
| Readers usually want the whole neighbour set | Readers want a page / window of neighbours |
| Appends are rare relative to reads | Appends are frequent and must not rewrite all sides |

**Layout is bound when the store is laid** (or per relation in that binding), not chosen ad hoc on each `put_edge`. Mixing layouts for one `(vertex, relation)` is refused. A later policy may migrate one relation (or one vertex) from compact to per-edge under the **same** services; that migration is this module’s, not a domain fork.

### Multiplicity and `side_ref`
This adapter can store many relation sides with the same `(from, relation, to)`. Each occurrence has a stable **`side_ref`** returned by `list_sides` / `get_side` / `put_edge` — the per-edge address, or a slot identity inside a compact value — so patch and end target one stored occurrence. A `side_ref` is an adapter location/reference, not the domain's `Graph_Edge_Identifier`.

A consumer that needs **at most one** edge for a given far vertex uses `put_edge` in replace-by-far mode (MERGE-like): `get_side` without `side_ref` answers that unique side. The capsule does not invent domain uniqueness rules beyond what the call asks.

## When not to use a graph layout
Not every sequence of facts is a graph. Forcing a graph view where the natural access is something else inflates both write cost (forward + reverse, relation keys) and retrieval cost (adjacency or prefix scans that a specialised structure would answer directly).

Prefer a **time-series** (or another non-graph) structure when **most** of the following hold:

- Each new fact is meaningful on its own and does **not** primarily mean “this vertex is related to that vertex” ([Modeling → Modeling State Change as Events](../../../modules/knowledge/modeling/modeling.md#modeling-state-change-as-events-not-destructive-updates) — inherently time-series readings).
- The dominant query is a **time range** (or latest-N) on one stream, not “sides of relation R from vertex V” in both directions.
- Maintaining a reverse edge would be noise: nothing asks “which streams mention this sample?” as a first-class neighbour read.

A Graph model is useful when the durable question is pairwise (or multi-way) **relatedness** between identities and both directions matter. A domain that needs both relatedness and a cheap temporal window can select a Graph realization and keep a separate time-series view for the window; the layout choice exists only in the retained Python realization and is not part of the Graph protocol.

## Contracts and migration boundary
The public Graph model is the core `Graph` abstraction. The existing Python migration runtime exposes relation-side operations and retains the old stored records while callers migrate; its relation-side representation does not carry `Graph_Edge_Identifier`. The Memory Open Graph protocol declares core `Graph` as its response, but the current Python `memory.open_graph` still returns `Graph_Store`; it is not yet a realization of that protocol response. A replacement realization must preserve graph, node, and edge identities and satisfy Graph's declared operations.

Remove the Python legacy runtime and its compatibility path only after every caller has moved to the core Graph contract, all persisted relation-side records have been migrated or deliberately retired, and no code opens an unscoped graph without Graph_Identifier. Record and verify those conditions in the migration check when runtime work is approved.

A graph-scoped lower key is formed from the selected Graph_Identifier and exact graph-local bytes. Its reversible encoding belongs to the realization and may map to the lower protocol's MemoryAddress representation. A Filesystem adapter maps lower addresses to File_URI at its own boundary, keeping Graph identifiers independent of path representation.

### Historical runtime methods (not Services)
This list records the private Python migration methods and their side-representation effects. The caller-facing boundary is the Memory Open Graph service; these details describe that implementation until the migration condition above is met.

- **`put_edge`** — add one directed relation side (or replace under expectation / by far vertex); when a reverse relation is supplied, also schedule its reverse-index side in the same `batch`. Answers conflict / refused / unavailable as the adapter contract does. Returns a storage-side `side_ref`, not a `Graph_Edge_Identifier`.
- **`put_edges`** — the same for a bounded list in one call → one memory `batch` (importers; Neptune/Gremlin-style batch adds).
- **`list_sides`** — page sides of `(vertex, relation)` with cursor, without a world scan. Order is **by `side_ref` ascending** unless the binding declares another total order (e.g. append order encoded in the ref). Each page element carries far vertex, fields token, and `side_ref`. Compact: one get, then page in process. Per-edge: `list` on the prefix. Optional cheap total when the layout can answer it.
- **`count_sides`** — cardinality of `(vertex, relation)` without returning members (degree-style checks and empty-vs-missing).
- **`get_side`** — one side by far vertex and/or `side_ref`: membership and fields without pulling every neighbour when the layout can answer cheaper.
- **`set_side_fields`** — replace the payload of an existing side (by `side_ref`) without changing endpoints; maps to industry SET/UPDATE on relationship properties.
- **`end_edge`** — mark a side ended (tombstone / validity end) so history remains readable; reverse ended in the same `batch`. This is Memar’s counterpart to industry DELETE while the memory contract still has **no erase** ([Memory Store → The contract](../../../modules/computer/memory/store/store.md#the-contract)): dropping a neighbour from a **compact** value is a replace of that adjacency blob (current view), not erasure of a past fact — domains that need the fact keep `end_edge` history instead of rewriting it away.
- **`reconcile_sides`** — optimistic compare-and-swap over `list_sides`, `put_edge`, and `end_edge` so the live far-vertex order on `(from, relation)` matches an ordered target list; retries on `Conflict`, `Graph_Error_Changed` when attempts are exhausted. Callers may scope which existing sides participate (e.g. skip orphans the domain does not own).
- **`ensure_side`** — at-most-one live side to a given far vertex on `(from, relation)`; optional fields replace via `set_side_fields` when the side already exists; ends extra sides first; same retry contract as `reconcile_sides`.

**Undirected** relations are two directed names written together (or one name used as its own reverse); a distinct undirected address kind is not required for v1. **Vertex create/delete** is out of this capsule — nodes exist when another module writes their parts (same split as SQL Graph node table vs edge table).

### Pattern match and paths
The retained runtime has structured match and path query implementations over its relation-side representation. They are not public Graph capabilities. Core Graph exposes node and edge membership and lookup through `Graph_Nodes` and `Graph_Edges`, and direct one-hop adjacency through `Adjacent`, `OutgoingNeighbors`, and `VisitOutgoingSlices`. The slice visitor supplies source Node, edge identity and fields, and target Node together for callers that need to inspect or traverse one neighborhood without materializing a neighbor-only set. Higher-level pattern matching, variable-length path traversal, and multi-hop expansion belong in separate Services only when their caller, Request, Response, ordering, limits, and refusal semantics are settled.

- **`match`** — evaluate a **structured** pattern (Khayyam types: steps, directions, relation Type_Identifier filters, optional field predicates keyed by field Type_Identifier and type-general ops, bound/unbound vertex slots). Returns rows of bindings (`vertex` / `side_ref` per slot). These query forms describe only the retained runtime's side representation. Any such capability exposed later belongs in its own Service with a settled Request and Response.
- **`path`** — bounded variable-length expansion from a start vertex over one or more relations (min/max hops; trail or acyclic mode). Answers reachability windows.
- **`exists`** — boolean/`limit 1` form of `match` or `path` without materialising every row (cheap “is there any?” for domain rules).
- **`expand`** — one hop from an already-bound vertex set (pipeline step for agents composing reads without re-stating a full pattern).

No caller-facing pattern, path, or expansion Service is declared. The previous query values used storage buffers and side references, and no production domain caller consumes them. A future query capability must name the graph by Graph_Identifier, use core graph identities, and specify ordering, limits, and refusal behavior in its own Service Request and Response. A text syntax may compile to those typed requests only after their semantics are settled.

### Inherited graph languages are references, not authority
GQL, openCypher, SQL/PGQ, Gremlin and kin are **evidence of repeated needs**, not models to copy wholesale ([Resist defaults that arrive with the medium](../../../modules/knowledge/cognition/cognition.md#resist-defaults-that-arrive-with-the-medium)). Weaknesses to keep out of Memar’s protocol:

| Inherited habit | Why it fails Memar | What we do instead |
| --- | --- | --- |
| Query as an opaque string (`GRAPH.QUERY`, Cypher blob) | Requirements need to be decidable before a capability is exposed | A future Service-local typed Request with settled semantics |
| One storage shape for every degree | Forces “millions of followers” into one mechanism | Consumer-chosen **layouts** (compact vs per-edge) |
| `DELETE` / `DETACH DELETE` as normal | Memory contract has **no erase** | `end_edge` / replace of current adjacency view |
| Graph DML mixed with arbitrary analytics in one language | Behavioural complexity; unclear ownership | Core Graph defines relatedness; optional query behavior requires a distinct Service with a named caller |
| SQL/PGQ graph as a thin view over arbitrary tables | Couples relatedness to relational packaging | Graph lays out over the **memory contract** (and key_value when needed) |
| Treating “everything connected” as graph | Inflates write/read cost | [When not to use a graph layout](#when-not-to-use-a-graph-layout) (time-series warning) |

Inspire adjacency and match **operations** from those systems; **critique** their packaging before adopting a name or syntax.

Derived / shortcut edges remain caches owned by the module that gives them meaning ([Relationship-distance queries](#relationship-distance-queries-traversal-vs-precomputed-edges); [Modules → Edge buckets](../../../modules/modules.md#edge-buckets)). A future multi-hop traversal or path Service must be declared only when its caller-visible semantics have a real owner; the core one-hop `VisitOutgoingSlices` operation does not expose or imply the legacy `match`/`path` behavior.

Adapters (files or other media) map addresses and values to their medium **after** these services are stable; they do not interpret relation vocabulary.

## Legacy runtime: binding a project's graph to lower memory
A software may hold many distinct Graphs. Each has its own `Graph_Identifier`, separate from every `Graph_Node_Identifier`, `Graph_Edge_Identifier`, and `Type_Identifier`. The Graph owner creates the identifier through `modules/identity/identifier` and persists it with its graph binding; an adapter does not mint a new Graph identity on open. A consumer selects a Graph by that identifier. The current legacy runtime scopes graph-local keys by prefixing the selected identifier to lower memory addresses; this is private framing and another adapter may choose a different mapping. The old runtime also accepts an unscoped opening for existing callers and data. Remove that path only after callers and stored data have migrated. The `memory` preference selects the lower memory module; the legacy `graph-layout` preference and default layout are implementation details scheduled for removal with this runtime. The caller-facing entry point is [`open-graph.kh`](../../../bundles/memar/services/memory/services/open-graph/protocol/open-graph.kh), whose response is the core Graph abstraction. Project configuration and lower-memory selection remain the memory service's concern. A lower adapter maps addresses and values at its own boundary; neither Graph nor its mathematical protocol names filesystem paths or File_URI.

The Python migration implementation treats an absent side as a non-match. It can order relation-side values using configured field types. These behaviors belong to the migration representation; the mathematical Graph contract defines behavior through its typed Graph operations.

