# Operation
An Operation supplies a Type identity for callable behavior. Service composes that identity. UI Command currently composes it as well, including for entries that cannot run. A UI entry's runnable status is a separate concern.

## Outcome branches
An invocation can succeed or fail. A receiver representing the completed outcome may select [OnSuccess](protocol/on-success.kh) or [OnFailure](protocol/on-failure.kh). The error returned by the selected scope describes failure of that scope.

An optional value may select [OnPresent](protocol/on-present.kh) or [OnAbsent](protocol/on-absent.kh). Presence describes the value's availability. A present value can itself represent a failed invocation. Each pair belongs on a receiver whose contract supplies the condition. The facets specify the contract; a concrete receiver supplies the execution behavior.
