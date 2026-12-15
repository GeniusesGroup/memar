# Operation
An Operation identifies callable behavior. Its outcome belongs to a particular invocation and may be inspected by a receiver that represents that outcome.

## Outcome branches
An outcome-aware receiver selects a branch when the invocation succeeds or fails. The realization interprets the branch scope under its control-flow contract. The error returned by running the branch describes failure of the branch itself. An error occurrence cannot represent a successful invocation. Presence and absence describe whether a value exists under its own contract, and need not imply success or failure.

The branch contracts are declared in [OnFailure](protocol/on-failure.kh) and [OnSuccess](protocol/on-success.kh). The receiver determines the outcome before choosing a branch. Ordinary callable operations need not carry an outcome.
