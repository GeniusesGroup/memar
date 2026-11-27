---
Title: "The Server Answers Requests Only"
Labels: Draft
Start Date: 2026-11-11
---
# The Server Answers Requests Only
A rule of this repository for the Memar server. The statement is the owner's, 2026-11-11: the server answers requests the way Memar's own RPC does and understands nothing of a command line or a file system, because an application made the Memar way must be compilable and runnable as a unikernel, and a dependency on a host's file system or shell in the server is a dependency in every image built from it.

## The rule
- **The server receives a request and sends an answer.** It names no command line, no MCP, no file, no folder, no environment variable and no terminal. How a request is made of what a person typed, and what the answer looks like when printed, are an adaptor's ([Memar Adaptor](../../../memar_adaptor/memar_adaptor.md)).
- **A request has a kind and a handler.** The intended server finds the handler of a kind among the modules the release declares as `<bundle>.<part>.handler` and hands it the request. A new way of asking is a new handler in an adaptor part, never an edit of the server. This repository's current Python path still loads adaptor handlers and translates CLI/MCP calls to command words.
- **A service takes what it needs as parameters** and answers a value. A service that reads the working folder, the environment or the standard streams, or that writes a file by a path it was not given, is not yet answerable by the server as a request; it is a debt, and the debt is stated where the service is declared.
- **The host is reached through a port.** The file system and git are not imported by the server image. A service that needs storage asks for it by an interface; the release binds the interface to the adaptor's `fs` or `git` part, and an image built for no operating system binds it to what the image has.

## Why it exists
A server that parses words and opens files is a shell with a service list attached. It cannot be a unikernel, and each new way of asking grows it. The owner found the server being given the command line, the file verbs and the git verbs at once. Process-global folder, environment and stream mutation also made overlapping calls unsafe; request-owned invocation context removes that dispatcher mutation, while each remaining service that reads globals is still a migration debt.

## Where this repository does not yet follow it
- The server image still declares adaptor handlers, including CLI and MCP, and translates CLI/MCP calls through the legacy command catalog. `dispatch.captured` and its process-global cwd, environment and stream mutation have been removed; each call receives an explicit Invocation_Context. A remaining command service that directly reads process cwd/environment or writes process streams does not yet honor its request context, so the server is not yet a host-independent image and does not yet answer typed service requests directly.
- The resident admits up to 64 CLI connections and 64 HTTP MCP requests at once. Every request executes in a resident thread; there is no invocation process or worker pool. A per-service serialization rule remains the service owner's responsibility where shared mutable state requires it.
- The CLI catalog is currently flattened to one call name shared with MCP. The [Service Call Name contract](../../../../modules/process/service/services/call-name/protocol/call-name.kh) governs name derivation; the Python bridge supplies provisional details from existing parser declarations until services provide their details directly. The bridge does not read or compile Khayyam source. UUID identity is unchanged, and catalog collisions are errors. Calls still travel as words and use existing handlers; migration to typed requests, host ports, and a server image without adaptor handlers is deferred.

## Keep it or drop it
An organization that never builds an image without an operating system may keep the command line in its server; the rule is then a statement of cost, not of ban.

## What this rule does not claim
- It does not say how the typed request is encoded; that is the request's declaration in Khayyam.
- This repository runs no check of it today; a check would list the modules the server's manifest declares and refuse a name that holds a command line or a file path.
