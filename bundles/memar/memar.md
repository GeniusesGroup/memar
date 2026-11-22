---
Title: "Memar"
Labels: Draft
Start Date: 2026-10-07
ID: 497607
---
# Memar
## Abstract
This bundle is the home of the **Memar server**: the program through which a person or an agent works on a repository the Memar way — creating a module or a service, generating a service's SDK, building and deploying an application. It is a [bundle](../README.md) rather than a module because it runs operations that modules own rather than owning one itself. Its Python server currently assembles a flat catalog of service calls and routes requests to handlers. The service call-name contract is being established in Khayyam; the Python client and MCP bridge still translate the catalog to command words for execution. The server's full separation from adaptor handlers and captured process surroundings, including a host-independent image, remains deferred.

## What belongs here
What only the server does: receiving a request for one of Memar's operations, routing it to the module that owns the operation, and answering. An operation another module owns stays in that module even when the server is how it is reached — Module as a concept is [`knowledge/modularity/`](../../modules/knowledge/modularity/modularity.md)'s, generating a service's SDK is [`process/service/`](../../modules/process/service/)'s, and a module's error SDK is [`process/error/`](../../modules/process/error/)'s.

## The server is a release, and a chat changes release only by an explicit update
The Memar server a chat reaches is compiled from the modules this bundle declares in its `manifest.yaml` by the target [`targets/python`](./targets/python/), into the `server` folder of a release, beside the face release. The server executable is also named `memar`; only the face has a `bin` shim. `bin/current` names the release new calls start; `bin/memar` / `bin/memar.cmd` start the small client ([`bundles/memar_adaptor/cli`](../memar_adaptor/cli/cli.md)), which sends the request's words to this server. Agent apps register the face script. The server currently loads adaptor handlers, answers requests one at a time, and gives captured process surroundings to runs; a waiting run may use a short-lived process. The request-only rule describes the intended boundary and records these implementation debts; the server is not yet a host-independent image. With words given on its own command line it also runs them in place, as a command, which is how a child process reaches a verb without asking the server it is part of. It ends after a while without a call and the next call starts it again.
- **The binary holds the code and finds none by the file system.** Documents, `.kh` files and the records branch are data and stay outside it; where the project is, is given to a call and is not read from the place of a code file.
- **A running server keeps the release it started with.** Each compiled release has its own resident state, so a client cannot attach to a different release's server. A change to the checkout reaches no running chat; only `memar_update` builds a new release and moves the pointer to it, and the previous release is kept to run if the new one does not start. No fingerprint of files and no replacement of a worker by a change of files is part of a call.
- **The notice that a newer release exists is written to `temp/memar.log` of the project** and is not shown at the next command.
- **The bundle names exactly the modules it uses and carries no others;** services, the module list and the faces (command line, MCP, a future HTTP) are separate, and no service names a face.
- **When an agent's change needs a release to take effect,** the rule [an agent that changed the server updates it](/modules-plugable/management/task/rules/an-agent-that-changed-the-server-updates-it/an-agent-that-changed-the-server-updates-it.md) says who calls `memar_update` and when.
