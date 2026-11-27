/* For license and copyright information please see the LEGAL file in the code repository */
import { validateSource, type ValidationQuestion } from "../../../khayyam/services/validate-source/validate-source.ts";
import type { SourceSnapshot } from "../../../khayyam/services/inspect-declaration/inspect-declaration.ts";

interface Request { proposal: ValidationQuestion["proposal"]; documents: SourceSnapshot[]; routes: { from: string; address: string; to: string }[] }

function routesOf(value: unknown): Map<string, string> {
  if (!Array.isArray(value)) throw new Error("routes must be an explicit address table");
  const routes = new Map<string, string>();
  for (const route of value) {
    if (route === null || typeof route !== "object" || typeof route.from !== "string" || typeof route.address !== "string" || typeof route.to !== "string") throw new Error("invalid address route");
    const key = JSON.stringify([route.from, route.address]);
    if (routes.has(key)) throw new Error("duplicate address route");
    routes.set(key, route.to);
  }
  return routes;
}

let input = "";
process.stdin.setEncoding("utf8");
for await (const chunk of process.stdin) input += chunk;
try {
  const request = JSON.parse(input) as Request;
  if (request === null || typeof request !== "object" || !Array.isArray(request.documents)) throw new Error("a request needs explicit source snapshots");
  const routes = routesOf(request.routes);
  const documents = new Map(request.documents.filter(source => source !== null && typeof source === "object").map(source => [source.uri, source]));
  const answer = validateSource({ proposal: request.proposal, overlays: request.documents }, {
    held: uri => documents.get(uri)?.text,
    version: uri => documents.get(uri)?.version,
    resolve(address, from) {
      const target = routes.get(JSON.stringify([from, address]));
      const source = target === undefined ? undefined : documents.get(target);
      return source === undefined ? { via: "request address table", because: `no supplied route and snapshot for ${address} from ${from}` }
        : { via: "request address table", found: { uri: source.uri, text: source.text } };
    },
  });
  process.stdout.write(JSON.stringify(answer) + "\n");
} catch (error) {
  process.stderr.write(JSON.stringify({ error: { type: "Validation_Request_Refused", reason: error instanceof Error ? error.message : String(error) } }) + "\n");
  process.exitCode = 1;
}
