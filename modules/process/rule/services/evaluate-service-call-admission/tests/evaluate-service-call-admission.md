---
Title: "Evaluate Service Call Admission"
Labels: Draft
---
# Evaluate Service Call Admission

## Subject

Process: `Evaluate_Service_Call_Admission`
Defining contract: [/modules/process/rule/services/evaluate-service-call-admission/protocol/evaluate-service-call-admission.kh](/modules/process/rule/services/evaluate-service-call-admission/protocol/evaluate-service-call-admission.kh)

These are contract expectations for the Process Rule admission Service. Its owner-service composition is specified by the [decision Widget](/modules/process/rule/widgets/service-call-admission/protocol/service-call-admission-decision.kh). No realization exists yet, so the checks have not run.

Tier: Integration  
Cost: 0 subprocesses, writes no files, waits on no clock  
`BUDGET_SECONDS = 5`

## E1 — A matching Role Allow permits one exact Service action

Given Dispatch selected a registered Request naming User U, Service S and action A; Role.List_User_Role_Assignment returns Role R for U; and Access Control lists R's matching Role_Service_Permission relation.

Expect admission only for the exact (S, A) pair.

## E2 — A different Service or action does not match

Given R allows (S1, A1), while the selected registration asks for (S2, A2) and at least one endpoint differs.

Expect no admission. Dispatch obtains S2/A2 from the selected Handler_Registration, never from a caller's request-body claim.

## E3 — Any explicit Deny defeats every Allow

Given one assigned Role or one declared User Label denies (S, A), while another Role or User Label allows (S, A).

Expect no admission and no handler invocation, even when every Rule condition passes.

## E4 — At least one Allow is required

Given no matching Role or User-Label Allow exists for (S, A) and no Deny exists.

Expect no admission.

## E5 — Trusted current Time_Point is used once per decision

Given Process_Request.Time_Asked falls inside a Rule time window but Read_Current_Time_Point returns a different server-side Time_Point.

Expect every applicable Rule condition in this decision to receive the same Read_Current_Time_Point sample; Time_Asked is ignored.

## E6 — Every applicable Rule condition must pass

Given Rule_Service_Access_Scope lists evaluator Services E1 and E2 for the exact protected Service/action; E1 returns IsSatisfied=true and E2 returns false or Error.

Expect no admission when E2 returns false. If a required Rule evaluator errors or is unavailable, return an Error and invoke no target handler. Each Rule service returns only its own condition result; the Process Rule Widget composes the owner facts and all applicable results.

## E7 — Complete stable pages are required

Given assigned Role, policy, and Rule-scope relations require multiple pages.

Expect the Widget to consume all pages, validate exact edge types and endpoints, require one stable revision for every page of each owner relation, and require one coherent Access Control Graph revision across all policy pages. An incomplete, stale, mismatched or failed page returns an Error and cannot admit.

## E8 — Missing or untrusted evidence cannot grant

Given the caller asserts a Label or Location without an owner-sourced fact, a required owner Service fails, a Rule condition is missing/unavailable, or a trusted Location observation is required but none exists.

Expect no admission when the caller has no matching owner-sourced policy fact. If a required Role, Label, Rule, Clock or future Location fact cannot be read or trusted, return an Error and invoke no target handler. A Label read establishes only that Label owns the returned relation; no Label, postal Address, or local network peer proves physical presence.

## E9 — User Labels drive Label policy; request payload claims do not

Given Label.Get_Labels returns a declared Label attached to User U and that Label allows (S, A); also assume a request payload contains a Label-like value but Label.Get_Labels returns no such Label for U.

Expect only the User-owned Label relation may match Label_Service_Permission. The request remains available to a Rule as the exact Process_Request, but the request's opaque payload is not reinterpreted as a Label fact or direct permission.

## E10 — Role assignment has no Group inheritance

Given U belongs to Group G and G has a Role assignment, but Role.List_User_Role_Assignment returns no direct assignment for U.

Expect that Group membership does not create a Role for U.

## E11 — Access Control does not require a Certificate for an established User

Given a trusted certificate-free authentication flow establishes User U and an applicable Allow exists.

Expect the same admission result without any identity Certificate.

## E12 — Organizational Certificate evidence does not change policy

Given two organizations establish identity proof with valid domain-bound Certificates over TLS 1.3 or another proof-of-possession protocol, then submit identical User/Request/Service/action/Rule facts.

Expect the same admission result regardless of transport or Certificate presentation.

Deciding observation: no Certificate or transport Type is an input to this service contract. Certificate validation and organizational trust remain Identity-owner behavior.

## E13 — An empty policy graph cannot authorize its own mutation

Given no Role or Label Allow relation exists and User U has no owner-sourced Role or Label, and U attempts to call an Access Control policy mutation service, a Role assignment service, or a Label mutation service.

Expect no admission and no policy, Role assignment, or Label mutation. The first policy must be installed through a trusted provisioning path outside ordinary application invocation; no caller may create the authority that would authorize that same caller.

## E14 — Label assignment is not a caller-supplied authorization fact

Given User U is allowed to invoke a Label mutation service only under a matching Role/Rule policy, and a request body asks to attach privileged Label L to U or another target.

Expect Dispatch to evaluate the admission Rule before its handler; the Rule reads Label.Get_Labels for U's existing Labels and receives the exact Process_Request as its input. The requested L does not grant permission to perform its own assignment or to call another service. Label remains responsible for validating and writing the assignment.

## E15 — Raw internal invocation is not an authorization decision

Given a trusted internal Service uses Process `Get_Service followed by the trusted caller's Do call` to call a user-scoped Service on behalf of User U.

Expect the raw Process invocation capability to make no User policy decision. The internal composition must first evaluate the Process Rule admission contract for the exact selected Service, Request, User and action; only explicitly composed trusted callers may hold the raw capability. This is a composition invariant, not a universal runtime enforcement claim.
