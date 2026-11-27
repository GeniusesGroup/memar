---
Title: "Memar MCP"
Labels: Draft
Start Date: 2026-11-11
---
# Memar MCP
## Abstract
This part of [Memar Adaptor](../memar_adaptor.md) serves Memar to an agent app over the Model Context Protocol. Agent apps connect to the resident server's authenticated loopback Streamable HTTP endpoint. The resident owns that listener, service registration and caches; each JSON-RPC request runs in the resident process. The old stdio bridge remains only as a compatibility entry point; installation registers the HTTP endpoint.

## What belongs here
- `handler.py`: the resident's stateless relay handler; `services/_tools.py` builds the MCP tool list from the flat CLI catalog; a tool call maps to the corresponding service arguments.
- The HTTP gateway is one resident-owned listener shared by agent apps. Its bearer capability is stored in the user's environment and the listener binds only to loopback.
- A release update changes the selected release. On the next ingress, the old resident drains accepted calls and exits before the selected release starts.
- HTTP requests are stateless JSON-RPC exchanges. The gateway does not create MCP session state or a worker process per request. Workspace selection uses an MCP `_meta.cwd` hint when the client supplies one, then `MEMAR_MCP_CWD`, `MEMAR_REPO`, and the installed app root.
- The former `mcp_worker` command remains a compatibility alias for the resident relay, so existing MCP launch settings continue to work without creating a per-session execution worker.
- Nothing of what a verb does; that stays in the module the verb names.

## Limit
A tool call is translated to the service's CLI argument shape and answered through the resident's registered handler. A typed request and structured result per service remain deferred. JSON-RPC request identity remains on the relay frame.

## Where it was
The package was first written as a bundle `memar_mcp`, withdrawn on 2026-11-10 into the command-line bundle, and moved here on 2026-11-11 when the command line, file system and git bundles became parts of one adaptor bundle.
