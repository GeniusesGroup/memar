---
Title: "Call Condition Service"
Labels: Draft
---
# Call Condition Service

## Subject

Process: `Call_Condition_Service`
Defining contract: [/modules/process/rule/widgets/call-condition-service/protocol/call-condition-service.kh](/modules/process/rule/widgets/call-condition-service/protocol/call-condition-service.kh)

These are contract expectations for the typed adapter from a Rule condition Service_Identifier to one registered Service. No realization exists yet, so the checks have not run.

Tier: Integration  
Cost: 0 subprocesses, writes no files, waits on no clock  
`BUDGET_SECONDS = 5`

## E1 — Invoke the exact evaluator

Given condition Service S is registered under Rule R and the caller supplies its declared service-condition or resource-condition Request.

Expect one invocation of S with that exact Request and the corresponding typed Rule_Condition_Response.

## E2 — Validate target contract

Given S is absent, its registered Request Type/Codec differs, or its Response Type/Codec differs from the expected condition contract.

Expect an invocation Error and no result that can be interpreted as satisfied.

## E3 — Adapter adds no Rule or access policy

Given S returns IsSatisfied.

Expect the adapter to return that condition result only; it does not select another Rule or combine final permission.
