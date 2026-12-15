# Service
## Model
- `(thing)-[:service_is]->(service)` — owned on thing as [service_is](../../identity/thing/edges/service_is/service_is.md); reverse `(service)-[:offers]->(thing)`

## Calling a Service
A Service composes [Handlers](protocol/handlers.kh). Consumers call Do through the Service or its SDK. An SDK can delegate work when the process permits delegation. Designated execution adapters such as sRPC call Process with a socket when needed, or nil when no connection is needed. Ordinary callers use Do, including for local calls and whenever the choice is uncertain. Both methods return the response and error separately. Registration and retrieval retain the Service and its metadata. Admission rules run in the processing path before invocation, outside the Service.

## Changelog
- 2026-12-14: Get_Service returns its executable Service and immutable Service_Registration from one atomic registry lookup; Dispatch owns face codecs and invocation.
- 2026-12-14: Independent review approved the module-local `req` Value Type alias under `primitive`; Process Service method signatures and local Request compositions use that alias for generic Process requests.
- 2026-12-14: Owner-directed deprecation: `services/declare-service/declaration.py` is legacy command-face metadata, not a Process Service abstraction or generator. New consumers must not use it. Existing consumers migrate their Python Service implementation to generator-python on the next functional change; the helper remains for unchanged faces until a kernel-neutral metadata contract replaces it.
- 2026-12-13: Owner-directed correction moves shared Service registration metadata under the Process Service service tree so core and pluggable modules never import the CLI bundle; Register_Service returns its typed Response with the registered Service_Identifier.
- 2026-11-13: A public Process `Service_Call_Name` abstraction was drafted for flat CLI/MCP routing. That responsibility is now owned by Dispatch, which derives the face's string name from service details; it is not part of the Process Service contract.
- 2026-11-17: An independent review approved the Service Contract clarification that Handler carries invocation errors separately from service-specific Response output (task `20261117-T052819Z-23492`).
- 2026-12-01: Service identity derives from its Operation Type_Identifier; generic Service no longer composes MediaType or generic Request/Response observers. Independent abstraction review approved this change for task `20261201-T064748.724964900Z-85F0022E360D6049`.
- 2026-12-14: Owner clarified that Process Service owns registration and retrieval; execution of Do belongs to the consuming runtime. Graph and Type tests now exercise their own invocation scopes without Process Registry calling Do.
- 2026-12-13: Owner-directed correction keeps Graph-bound registrations out of the process-wide catalog. A consumer creates one isolated Process Service registration scope and binds its own Graph runtime to the Service.
