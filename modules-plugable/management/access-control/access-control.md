# Optional Access Control Policy Capability
The stable access decision, cross-domain permission relations and typed service contracts are owned by [core Management Access Control](/modules/management/access-control/access-control.md). This mirrored module may attach removable policy persistence, organization-specific Rule evaluation or adapters only through those core contracts. It does not own a second Access Control model or redeclare the core's decision services.

The edge documents and protocol files currently below this module are legacy draft copies. The corresponding core graph contracts are now drafted in `modules/management/access-control/edges/`; keep these legacy paths recoverable until their source-to-destination review and importer audit are accepted. No runtime policy adapter is implemented.

The following sections describe the former plugin-first proposal for historical context. The active core boundary is [Management Access Control](/modules/management/access-control/access-control.md); this plugin does not redefine it.

## Responsibility boundary
- The core Access Control module owns service/action and per-resource decisions, the permission relations and the service contracts.
- This mirrored plugin may own an optional policy adapter only through an explicit core contract; removing it leaves the core contract meaningful and causes missing policy capability to fail closed.
- Role owns User-to-Role assignment; Label owns label assignment; Rule owns its condition; Process owns Request; Dispatch owns invocation; Service owns its identifier and Process Action owns the shared action vocabulary; Type and resource domains own their records.
- Authentication, identity Certificates, TLS, private-key custody, CORS, Request provenance and legal delegation remain with their existing owners.
- Computer Type/Capsule method-use policy remains with Computer and is separate from User-to-Service authorization. The old `type-use-permission` draft here is historical and must not be treated as the core Access Control edge.

## Former graph proposal
The canonical graph proposal now lives in [core Access Control](/modules/management/access-control/access-control.md). It includes Role-to-Service/action and Role-to-Type/action Allow/Deny relations, Label-to-Service/action and Label-to-Type/action Allow/Deny relations, and scoped Rule conditions bound to exact actions. The old copies below are kept intact while their source paths, hashes and importers are checked; do not add new behavior to them. The graph has no generic `Attribute_Access_Policy` or `Authorization_Attribute` bag.

Role owns its User assignment edge; Group membership does not imply a Role. Label owns `(thing)-[:label]->(Label)`. Rule owns its condition and behavior. Service/action admission and resource decisions are distinct. Any matching explicit Deny defeats every Allow; missing or failed conditions fail closed.

## Identity and transport
Access Control consumes an established User identity and does not require a Certificate. A user may authenticate with password plus OTP and enroll a public key while keeping the private key in TPM-backed hardware; those authentication and custody contracts belong to Computer/Identity.

A valid domain-bound identity Certificate with proof of private-key possession may establish organizational identity or trust. It is optional authorization evidence, not an Access Control policy input. TLS 1.3 is one transport that can carry mutual Certificate proof; another proof-of-possession protocol may carry the same identity relationship. A local node does not need a Certificate unless the hardware-providing organization requires one. Identity owns Certificate validation and organizational trust; Computer owns private-key custody.

A Knowledge Certificate certifies knowledge or skill and is not a cryptographic identity Certificate.

## Request and enforcement
Process durably registers a Request before its event. The event may trigger policy evaluation, but the existing EventListener contract returns nothing and dispatch does not carry listener failures. Process/Dispatch must await an explicit decision bound to that registered Request and selected Service registration before invoking a handler. A missing, stale or failed decision cannot permit invocation.

After response preparation, the resource-owning boundary checks each resource and withholds denied direct reads or filters denied collection members before serialization. A service-level Allow does not bypass a resource-level Deny. Request's `authorized_by` remains provenance owned by Request, not an Access Control permission edge.

## Source preservation and migration map
All retired source files below were found in the Windows OS Recycle Bin during the read-only inventory on 2026-12-03. Payload hashes were computed; the Recycle Bin was not changed. Keep those sources recoverable until the owner confirms the migration. This map preserves path names as well as concepts; a filename listed as “rejected” remains useful evidence but is not active contract.

### Retired `modules/rights/authorization/` (17 files)
`protocol/authorization-targets.kh`; `protocol/service-request-authorization-scope.kh`; `services/authorize-service-call/protocol/authorize-service-call.kh`; `services/authorize-service-call/protocol/request.kh`; `services/authorize-service-call/protocol/request.observers.implements.kh`; `services/authorize-service-call/protocol/request.observers.kh`; `services/authorize-service-call/protocol/response.kh`; `services/authorize-service-call/protocol/response.observers.implements.kh`; `services/authorize-service-call/protocol/response.observers.kh`; `services/authorize-timeline-placement/protocol/authorize-timeline-placement.eng.kh`; `services/authorize-timeline-placement/protocol/authorize-timeline-placement.kh`; `services/authorize-timeline-placement/protocol/request.kh`; `services/authorize-timeline-placement/protocol/request.observers.implements.kh`; `services/authorize-timeline-placement/protocol/request.observers.kh`; `services/authorize-timeline-placement/protocol/response.kh`; `services/authorize-timeline-placement/protocol/response.observers.implements.kh`; `services/authorize-timeline-placement/protocol/response.observers.kh`.

Meaning/disposition: `Authorization_Targets` and `Service_Request_Authorization_Scope` described exact target projection from a typed request, not a caller claim. Keep that requirement in the route-adapter contract; reject the generic target collection/port. The generic `Authorize_Service_Call` intent belongs in the Management Access Control service. `Authorize_Timeline_Placement` (User + Timeline + Content -> Boolean) is preserved as a rejected domain-specific example; Timeline/Content do not belong in generic service authorization.

### Retired Process and Dispatch request-boundary drafts (17 files)
`modules/process/widgets/request-boundary/` (7): `protocol/request-boundary.kh`, `protocol/request.kh`, `protocol/request.observers.implements.kh`, `protocol/request.observers.kh`, `protocol/response.kh`, `protocol/response.observers.implements.kh`, `protocol/response.observers.kh`. Meaning/disposition: Process admission composing identity and Access Control. Current replacement location is `modules-plugable/process/widgets/request-boundary/`; its identity contract must be transport-independent.

`bundles/memar/services/dispatch/widgets/request_boundary/` (10): `protocol/authenticated-server-call.kh`, `protocol/request-boundary.kh`, `protocol/request.kh`, `protocol/request.observers.implements.kh`, `protocol/request.observers.kh`, `protocol/response.kh`, `protocol/response.observers.implements.kh`, `protocol/response.observers.kh`, `protocol/selected-service-call.kh`, `protocol/selected-service-request.kh`. Meaning/disposition: the old widget mixed transport identity, route selection, policy call, registry and handler invocation. Process owns admission; Dispatch retains route selection and same-registration enforcement. Map each selected-call/handler invariant to its present Dispatch contract before retiring any additional path.

### Retired `modules-plugable/management/authorization/` (5 files), plus companions
Files: `authorization.md`, `protocol/data_model.kh`, `protocol/dt-access.kh`, `protocol/dt-policy.kh`, `protocol/group-policy.observers.kh`; companion `README.md` only pointed to `authorization.md`, and `authorization.handoff.md` records conversion history/open questions.

Meaning/disposition: `(Group)-[:group_rule_authorization]->(Rule)` is a candidate, not ratified. Preserve `GroupPolicy` (U16), `ContentAccess` (U8), visibility ideas Public/Private/PrivateInDepartment/PrivateInRole, friendship-cycle flags, and the unresolved content/group distinction as unratified source terms. Do not turn Group membership into Role assignment.

### Other retired relevant files
- `modules/process/operation/protocol/authorization.kh`: `Authorize` plus `authorize()`; commented archived memar-js CRUD and UserType sketches (Person, Thing, Organization, Application, All and localized names). Process Action owns action vocabulary; the old general authorization port is not active.
- `modules-plugable/management/access-control/protocol/group-user-access-control.kh`: a `GroupUserAccessControl` record combined Group, User, AccessControl, Request, creation time and versioned storage. Preserve as a rejected mixed-owner record; do not revive without one lifecycle owner.
- `modules-plugable/management/access-control/README.md`: pointer to `access-control.md`; alias-only retired filename.
- `modules-plugable/management/access-control/access-control.handoff.md`: competing app-connection Allow/Deny, ZTNA ContextGraph/Matcher/Policy/AccessGrant, and Group/Rule/Selector sketches; `Where/When/Which/What/How/If` vocabulary; open application-identity and group-overlap questions; all sixteen legacy errors: `UserNotAllow`, `UserNotOwnRecord`, `NotAllowSociety`, `DeniedSociety`, `NotAllowRouter`, `DeniedRouter`, `DayNotAllow`, `DayDenied`, `HourNotAllow`, `HourDenied`, `ServiceNotAllow`, `ServiceDenied`, `CrudNotAllow`, `CRUDDenied`, `NotAllowToDelegate`, and `NotAllowToNotDelegate`. The sketches and error names are source history, not selected policy behavior.
- `modules-plugable/management/authorization/authorization.handoff.md`: records why GroupPolicy/ContentAccess were named, what remained unconverted, their overlap with GroupUserAccessControl, and missing mutator/flag semantics. It is preserved by filename and this summary.

### Prior drafts and current destination
- The retired main `protocol/` names `authorization.kh`, `role-service-permission.kh`, `attribute-access-policy.kh`, `authorization-request.kh`, `authorization-attribute.kh`, `authorization-attributes.kh`, and `role-assignment-source.kh` remain preserved in the OS Recycle Bin and task snapshots. The generic `Attribute_Access_Policy`, attribute bags and duplicate Role assignment port remain rejected. The broad target projection was split: `Authorize_Service_Call` names User, Request, Service and action; `Authorize_Resource_Access` separately names a Type and one resource Identifier.
- `modules/process/rule/edges/authorization/authorization.md` remains preserved in the OS Recycle Bin after its untyped `authorization_for/authorization_by` proposal was replaced by the typed Rule-Service and Rule-Type scope drafts. Request's `authorized_by` remains provenance owned by Request.
- `modules/math/type/protocol/type-use-authorization.kh` and `.eng.kh` remain Computer-owned source contracts. The old `type-use-permission` edge copy under this plugin is not User-to-Service authorization and is not part of the new core graph; its destination within Computer and its references still require a separate meaning-based migration.
- `modules-plugable/net/http/headers/const.kh` CORS `Access-Control-*` terms, legal rights/delegation authorization, and the Knowledge Certificate have different meanings; retain them with their owners and do not mass-move by word match.

## Prior sketches
The existing `app-connection.kh` holds commented Allow/Deny fields for Societies, Routers, Weekdays, DayHours, Services and CRUD, with What/How/If placeholders, `GiveFullAccess`, and Syllab/JSON codec sketches. `internal/access_control.kh` holds a commented ContextGraph/Matcher/Policy/AccessGrant design with inheritance and deny-overrides. Both are unratified alternatives; neither supplies current policy semantics. The old `errors/` catalog retains sixteen English/Persian error names and messages from those sketches. The exact filenames and meanings are retained above; no old allow/deny composition is selected.

