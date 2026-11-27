---
Title: "Memar"
Labels: Draft
Start Date: 2026-10-07
ID: 497607
---
# Memar
## Abstract
This bundle is the home of the **Memar server**: the resident program through which a person or an agent works on a repository the Memar way. It assembles the flat service catalog and routes requests to their handlers. CLI, MCP and future faces send explicit request context to the resident; this Python realization still adapts service calls through the command catalog.

## What belongs here
What only the server does: receiving a request for one of Memar's operations, routing it to the module that owns the operation, and answering. An operation another module owns stays in that module even when the server is how it is reached — Module as a concept is [`knowledge/modularity/`](../../modules/knowledge/modularity/modularity.md)'s, generating a service's SDK is [`process/service/`](../../modules/process/service/)'s, and a module's error SDK is [`process/error/`](../../modules/process/error/)'s.

## The server is a release, and a chat changes release only by an explicit update
The Memar server a chat reaches is compiled from this bundle's `manifest.yaml` by [`targets/python`](./targets/python/), into one `Memar.exe` artifact on Windows or `Memar` artifact on Linux. One resident server process owns the CLI socket, authenticated loopback Streamable HTTP MCP endpoint, loaded handlers and service caches. No backend child or per-request process is created. A transitional release may run checkpointed data-migration maintenance children; the resident controls and reaps them. The artifact filename is separate from the OS process display name, which is `Memar`. The stable `MEMAR_APP/memar` launcher starts the client, and the client finds or starts the resident before forwarding a call. The resident stays warm by default. CLI requests carry cwd, environment and lazy stdin; HTTP MCP uses a supplied `_meta.cwd` hint, then `MEMAR_MCP_CWD`, `MEMAR_REPO`, and the app root. Each handler receives request-owned context; dispatch does not change process cwd, environment or standard streams. The gateway admits at most 64 active CLI and 64 HTTP requests; saturated HTTP admission returns 503 and saturated CLI admission returns a busy response. Accepted requests run in resident threads, and shutdown drains them before returning. `MEMAR_SERVER_IDLE` governs resident server lifetime. There is no request worker idle timeout.
- **The binary holds the code and finds none by the file system.** Documents, `.kh` files and the records branch are data and stay outside it; where the project is, is given to a call and is not read from the place of a code file.
- **A release owns one resident.** Installed releases share `MEMAR_APP/.resident/state.json`; the locator authenticates the active release's resident. On an update, activation drains the old resident and starts the selected release. The CLI socket and MCP HTTP endpoint belong to that release process; there is no backend process or request worker. The updater verifies the artifact and its CLI/MCP calls before moving `MEMAR_APP/current`; active releases are retained while in use.
- **The notice that a newer release exists is written to `temp/memar.log` of the project** and is not shown at the next command.
- **The bundle names exactly the modules it uses and carries no others;** services, the module list and the faces (command line, MCP, a future HTTP) are separate, and no service names a face.
- **When an agent's change needs a release to take effect,** the rule [an agent that changed the server updates it](/modules-plugable/management/task/rules/an-agent-that-changed-the-server-updates-it/an-agent-that-changed-the-server-updates-it.md) says who calls `memar_update` and when.
