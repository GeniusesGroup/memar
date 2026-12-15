---
Title: "Service Contract"
Start Date: 2026-10-05
ID: 497544
---
# Service Contract
The condition a module's own work must satisfy before the rest of this repository may treat it as a service anyone else can use.

## The rule
**A Service composes `Observer_Service_Identifier`.** Its `GetServiceIdentifier` returns the Service's domain identifier. `Operation` composes `Observer_Operation_Identifier`, and both views name the same underlying Type identity. Callers referring to a Service use `GetServiceIdentifier` on the Service. They do not read an `operation_id` field or substitute `GetTypeIdentifier` for the Service observer. This follows [A Domain Identifier Composes Identifier](../../../identity/identifier/rules/domain-identifier-composes-identifier/domain-identifier-composes-identifier.md).

When a module offers something to callers outside itself, it offers it **as a service: one folder under its own `services/`, whose contract a caller can read without reading the module.** A service that a caller cannot understand from its own folder has not been offered; it has been exposed.

**A service declares its inputs and outputs as separate Request and Response abstractions under its own `protocol/`.** They compose [Process_Request](../../request/protocol/request.kh) and [Process_Response](../../response/protocol/response.kh). The Service composes the metadata and lifecycle observers it needs; the operation is not declared as a custom `Do`, `Check` or other action method on the service abstraction. The service invocation's outcome is carried by its [Handlers](../protocol/handlers.kh) abstraction: Do and Process return Process_Response and Error as separate results. Service composes Handlers, so this error channel is part of the Service contract. A service-specific Response describes the successful output only; it does not transport invocation errors through a GetError method.

**The service-specific request observer declares GetRequest with the service's own Request abstraction as its result; its response observer declares GetResponse with the service's own Response abstraction.** The intended relation to the general Observer_Request or Observer_Response is listed by [DeclaredAbstractions](../../../math/type-implements/protocol/implements.kh), following the [intent rule](../../../math/type-implements/rules/intent-via-implements/intent-via-implements.md). The generic observer is not composed merely to express that intent. The service composes its specific observers alongside Service. A reviewer distinguishes those typed surfaces and declared targets from independently established structural conformance; the declaration alone creates no universal result covariance.

**A graph-edge service names the exact directed relation it operates on.** Its local name is `<Action>_<Edge_Name>`: `Add_<edge>` adds one relation, `End_<edge>` ends one relation where ending is supported, `Get_<edge>` reads a relation whose cardinality is at most one for the supplied endpoint, and `List_<edge>` pages through zero or more relations. The edge name keeps the model's direction (`reply_to` and `reply_of` are distinct). The service name does not repeat its domain, which is already part of the service address. A `List_<edge>` contract states its endpoint and returns relation records for that edge only; it does not silently hydrate endpoint nodes or combine other relations. This makes the graph operation, query scope, and one-operation response boundary visible in the service name and its own contract.

**Graph's structural edge-index query is a narrow exception.** The core Graph module may name its generic endpoint-index query `List_Edges_By_Endpoint`. It selects one endpoint, one direction, and an optional edge Type, and returns bounded pages of edge records with endpoint identifiers, without hydrating endpoint entities. Its opaque cursor binds Graph, endpoint, direction, Type, and Graph revision. A page whose revision changes during assembly, or a continuation whose revision is stale, is refused as stale. This structural query is not a domain relation List and does not replace a domain-owned `List_<Edge_Name>` for one directed relation.

**A non-edge service names one act and its subject once.** Prefer `<Action>_<Subject>` from the service's established action vocabulary: `Add_`, `Register_`, `Set_`, `End_`, `Delete_`, `Get_`, `Read_`, `Has_`, `Resolve_`, `Count_`, `List_`, and `Filter_`. Their cardinality, access-path and response rules are defined by [Service Query Faces](./ids-or-detail-never-both/ids-or-detail-never-both.md). Examples in Process Services: `Register_Service`, `Delete_Service`, `Get_Service` by `Service_Identifier`, `List_Services`. Do not invent parallel verbs (`Find`, `Commands`, `Dump`, `Search`, `Catalog`) for the same job as `List` or `Get`. The service name does not repeat its domain. Free-text index and ranking stay with the Text module (or a widget); a `List_`/`Get_` of another domain does not reimplement Text by renaming a field to String.

The complete naming and response boundary for `Get_`, `Read_`, `Has_`, `Resolve_`, `Count_`, `List_`, and `Filter_` is in the Draft rule [Service Query Faces](./ids-or-detail-never-both/ids-or-detail-never-both.md). This Service Contract supplies the common service shape and the operation's owner; that rule supplies the read cardinality, access path, pagination, and cache boundary.

**A base service does one job.** One service abstraction declares one operation. Join and leave, or add and set-roles, are two services. A service does not also write a fact another service, or another domain, already owns: a join that accepts roles while a role service also writes roles is two services doing one job. A handler keeps no private response cache; caching a service answer follows the SDK's rule ([A Service's SDK Is the Only Place Its Answers Are Cached](./sdk-caches-answers/sdk-caches-answers.md)). When one caller-facing act needs several jobs or edges, a Widget method composes the owner Services' SDK functions. The host invokes that method locally; it is not a Process Service endpoint. Each owner Service remains independently Requestable ([Widget Aggregates](../../../computer/ui/rules/widget-aggregates/widget-aggregates.md)).

**A service's contract is its request and its response.** Adding, reading, and ending a record are those services. A `*_Store` whose methods repeat those acts is an ecosystem repository and is refused, in the module protocol and beside the service. What several services share of a graph is the graph module's, imported.

**What a service takes and gives back is composed.** The subject's identity is the domain's `<Subject>_Identifier`, and its observer, declared once ([A Domain Identifier Composes Identifier](../../../identity/identifier/rules/domain-identifier-composes-identifier/domain-identifier-composes-identifier.md)). The request and the response **compose** that observer (and the subject's own observer when the payload is the subject), whose methods already expose the value — for example `Get_Service_Request` composes `Observer_Service_Identifier`, `Register_Service_Request` composes `Observer_Service`. A neighbour's subject is named by that neighbour's identifier the same way. **Do not invent parallel `Get…` methods on the Request or Response** for an identity or subject the owner already exposes through an `Observer_*` ([Observer and Mutator](../../../math/type/rules/observer-mutator/observer-mutator.md)). A distinct method name on the request is allowed only when the service truly needs a different observation than the type's observer provides. One `Get_<Subject>` takes the domain identifier; a second Get that only swaps `Type_Identifier` for bare `Identifier` is not a second service.

A service's contract states five things, and a caller who reads nothing else must be able to answer all five from it:

| What the contract states | Where a caller reads it |
| --- | --- |
| **What the service does**, in one sentence that names its subject rather than its mechanism | the service's own declaration |
| **What it takes**, as abstractions named and included by URI — never a host type the caller must already know | the service's `protocol/` |
| **What it may refuse with**, through the Handler's separate Error result, with each concrete error meaning | the Handler contract and the module's `errors/` |
| **What it gives back**, as abstractions named as plainly as what it takes | the service's `protocol/` |
| **What it does not do**, so a caller is not left inferring a guarantee the service never made | the service's own declaration |

These five are the whole of the obligation, and they are what makes a service reviewable by someone who does not maintain it. A caller's question is not "how is it built" but "what does this do, what does it need from me, what can go wrong, what do I get back, and what am I not promised" — and a contract that cannot answer those without a tour of the implementation has not stated them.

## Why this is a Rule and not advice
A service is the one place where a module's work becomes another party's dependency, and that changes who must be able to read it. Everything else a module holds may be organized for whoever maintains it; a service is organized for its callers. The repository already says the half of this that concerns Rules — a module's `rules/` folder holds the executable conditions its subject is under, and a module's `protocol/` holds what it exposes — and this Rule joins them into the shape a service takes.

**Enforcement class:** governance report. Nothing in the toolchain refuses a module that has no service contract today, so this is checked by review and not by a gate. That is a deliberate gap rather than an oversight: a check for "does this folder state five things" would be a check over documents, and the documents' own content rule already governs them.

**Scope:** repository. A service crosses modules, so the condition is about a folder's shape rather than about one unit's correctness.

## What a service is not
- **Not a shared library.** A library is included and called; a service is addressed, and its address and its refusals are part of its contract. Putting a library's declarations in a `services/` folder names it something its callers cannot rely on.
- **Not the module itself.** A module with no caller outside it has no service, however large it is. This repository has both shapes side by side today — `modules/process/service/` and `modules/process/service/` are two different subjects, and the difference between them is not visible from their names.
- **Not a mechanism moved out for reuse.** A mechanism whose subject is no particular module's may be language-independent, in which case its home follows its subject ([Rule → Which Module a Rule Belongs To](../../rule/rule.md#which-module-a-rule-belongs-to)) — that is a placement question and not a service contract.

## Why it is here
The owner asked for it on 2026-10-05, and the reason is reviewability rather than design taste. A caller — or the repository's owner — cannot form an opinion about a module that offers a service when the service's contract is scattered across the module's implementation and can only be assembled by reading the code. Five stated things in one folder is what makes the module answerable without a tour.

## What this rule does not claim
- It does not claim every module needs a service folder. A module nobody outside calls has nothing to offer.
- It does not state how a service is addressed, reached, or registered; [`modules/process/service/`](../services/) ( Register_Service, Delete_Service, Get_Service, List_Services) is the subject of that, and this rule does not restate it.
- It does not make the five things a protocol document. A service's own declaration is its contract; what a protocol is for is elsewhere.
