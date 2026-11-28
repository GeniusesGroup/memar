---
Title: "Memar CLI"
Labels: Draft
Start Date: 2026-11-10
---
# Memar CLI (a part of Memar Adaptor)
## Abstract
This part of [Memar Adaptor](../memar_adaptor.md) is how a person or an agent types Memar: the program `memar`, which is a small client. The server assembles one flat service-call catalog shared with MCP. The [Service Call Name contract](../../../modules/process/service/services/call-name/protocol/call-name.kh) derives each name from service details, with explicit declaration details taking precedence. Until services declare those details directly, a Python bridge supplies provisional details from existing command declarations. That bridge does not read or compile Khayyam source. The CLI presents flat names such as `memar task_ensure`, `memar content_get_section`, `memar mcp_serve`, and `memar git_commit`; root operations include `memar_install` and `memar_update`. The client still sends command words and execution still uses the server's adaptor handlers.

## What belongs here
- `memar`, the client: finds the project, finds or starts the server, sends the call, writes the answer. It is built without the rest of Memar and knows no verb; the few calls it treats apart are listed in `face_policy.py`.
- `router.py`: the service catalog assembled from `describe(verbs)` / `DECLARATIONS`, flattened for the CLI and MCP. Domain twin files do not declare a public group; a silent legacy nest keeps provisional Details.Domain from the folder leaf. It is loaded once in the resident. `MEMAR_SERVER=0` is a refused legacy setting; it cannot bypass the shared resident. The root-help contract is [`root-help.kh`](protocol/root-help.kh): `memar --help` gives concise invocation guidance; one call's interface is `memar WORDS --help`. Domain listing is Process Services `List_Services` / `List_Services_By_Labels`.
- `call_names.py`: the provisional Python bridge that derives one flat name for both faces and rejects collisions. The Khayyam contract is [Service Call Name](../../../modules/process/service/services/call-name/protocol/call-name.kh); its Python primitive is [`call_name.py`](../../../modules/process/service/primitive/call_name.py). The bridge adapts existing declarations until services provide details directly.
- `derive.py`: the CLI declaration adapter for services that use `modules/process/service/primitive/declaration.py`; it registers their arguments and run behavior with the router.
- `handler.py`: the handler of the kind `words`, loaded in the resident. Each request carries cwd, environment, lazy input, identity and session explicitly. Dispatch does not modify process cwd, environment or streams; handlers that need request-specific values consume their Invocation_Context. Accepted calls overlap in bounded resident threads, and synchronization for shared service state remains service-owned.

It does not own service behavior; that stays in the modules the call names.

## How it is invoked
- **Shell / agents without MCP:** `memar …`; PATH points at the client of the release. Each service is invoked by its flat call name (for example, `memar task_ensure`).
- **Agent apps (Cursor, …):** `memar mcp_serve` from the same PATH entry; it relays the app's messages to the server one line at a time ([mcp part](../mcp/mcp.md)).
- **Legacy MCP command:** `mcp_worker` remains accepted as a compatibility alias and follows the same resident relay path; it does not launch a request worker.
- **Source run:** `python bundles/memar_adaptor/cli/memar …` finds or starts the same source resident and executes handlers inside the resident.

## Relation to the server
[`bundles/memar`](../../memar/memar.md) is the server. One release carries a Windows `Memar.exe` client artifact for `cmd.exe` and a same-content extensionless `Memar` resident artifact; Linux uses one executable named `Memar`. Role is selected through arguments, and the resident process image is `Memar` on both platforms. The stable client shim is `MEMAR_APP/memar.cmd` on Windows and `MEMAR_APP/memar` on Linux; the installer writes only the host platform shim. Each ordinary service call reaches the shared resident.
