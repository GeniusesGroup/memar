---
Title: "Dispatch Invocation Admission"
Labels: Draft
---
# Dispatch Invocation Admission

## Subject

Process: `HandleInvocation`
Defining contract: [/bundles/memar/services/dispatch/protocol/invocation-handler.kh](/bundles/memar/services/dispatch/protocol/invocation-handler.kh)

These are expectations for identity, policy admission and invocation binding. `dispatch.invoke_admitted_registration` awaits the supplied Process Rule Service and directly calls `Do` on the Service carried by that exact selection; its unit checks cover registration facts, same-Service invocation, denial/error refusal and missing identity. The legacy `dispatch.handle` run-reference path and the ordinary CLI/MCP router do not select Process Service registrations and do not call this gate. Production route selection, an executable Process Rule admission Service, and a trusted User identity source are still absent.

Tier: Integration  
Cost: 0 subprocesses, writes no files, waits on no clock  
`BUDGET_SECONDS = 5`

## E1 — Admission and invocation use one selection token

Given Dispatch resolves a route, selects one core Service registration token T, decodes Request Q for T's Service S and action A, and the authenticated call carries required User identifier U.

Expect the Dispatch-owned `InvokeSelectedCall(selected-call)` boundary to build the Process Rule admission request from that same selected call, await `Evaluate_Service_Call_Admission`, and invoke its registration with its Request only when `IsAdmitted=true`. The boundary accepts no independent admission response.

## E2 — Denial or failure invokes no handler

Given Process Rule denies, its admission call errors, or required identity/request facts are missing.

Expect no registered handler to run and no success response to escape.

## E3 — Caller projection cannot replace registration metadata

Given a request body claims a different Service or action than the selected registration token.

Expect Process Rule to receive Service/action from that token; caller body claims do not select the policy target.

## E4 — Resource checks stay after preparation and before serialization

Given service admission succeeds and a handler prepares a direct resource or collection.

Expect the resource owner boundary to call Access Control with each exact prepared resource before serialization, withholding a denied direct read or filtering denied collection members.

## E5 — Route metadata must match the core registration

Given the bundle route projection and Process registration metadata and retrieved Service disagree about Service identifier, action, Request/Response/Error Type, or the Dispatch face has no valid codec for the selected typed Request/Response/Error.

Expect Process registration metadata mismatches and invalid/missing face codecs to fail before Process Rule admission or handler invocation. The retrieved Service and its Process-owned registration metadata are compared with the route; face codec validation remains in Dispatch.

## E6 — Established identity does not require Certificate evidence

Given a trusted certificate-free flow has already established User U and supplies that identity to Dispatch.

Expect the authenticated call to require a User_Identifier observer for U, and the admission Rule to use U without any Certificate input or a required Request_Boundary adapter.

## E7 — An admission for another selected call cannot be substituted

Given concurrent calls A and B select different registrations, requests or Users, and Process Rule admits B but denies A.

Expect Dispatch to admit and invoke each call within its own `InvokeSelectedCall` operation. Because no caller-supplied admission response is accepted, B's permitted response cannot be paired with A; A's handler does not run.

## E8 — Organizational Certificate proof remains an optional identity input

Given an organization uses a valid Certificate proof to establish User U before constructing the authenticated call, or a person establishes U through a certificate-free flow.

Expect Dispatch and Process Rule to receive the same User identifier and make the same admission decision for otherwise identical selected call facts. The authenticated call contract carries established User identity, not the Certificate or its transport.
