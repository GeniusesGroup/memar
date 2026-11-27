/* For license and copyright information please see the LEGAL file in the code repository */

import { inspectDeclaration, type SourceSnapshot } from "../../../khayyam/services/inspect-declaration/inspect-declaration.ts";

interface Request {
  uri: string;
  position: { line: number; character: number };
  documents: SourceSnapshot[];
  routes: { from: string; address: string; to: string }[];
  expectedVersion?: number;
}

function valid(value: unknown): value is Request {
  if (value === null || typeof value !== "object") return false;
  const request = value as Request;
  if (typeof request.uri !== "string" || request.position === undefined || request.position === null ||
    !Number.isInteger(request.position.line) || request.position.line < 0 ||
    !Number.isInteger(request.position.character) || request.position.character < 0 ||
    !Array.isArray(request.documents) || !Array.isArray(request.routes)) return false;
  if (request.expectedVersion !== undefined && (!Number.isInteger(request.expectedVersion) || request.expectedVersion < 0)) return false;
  const uris = new Set<string>();
  for (const document of request.documents) {
    if (document === null || typeof document !== "object" || typeof document.uri !== "string" ||
      typeof document.text !== "string" || uris.has(document.uri) ||
      (document.version !== undefined && (!Number.isInteger(document.version) || document.version < 0))) return false;
    uris.add(document.uri);
  }
  const routes = new Set<string>();
  for (const route of request.routes) {
    if (route === null || typeof route !== "object" || typeof route.from !== "string" ||
      typeof route.address !== "string" || typeof route.to !== "string") return false;
    const key = JSON.stringify([route.from, route.address]);
    if (routes.has(key)) return false;
    routes.add(key);
  }
  return uris.has(request.uri);
}

let input = "";
process.stdin.setEncoding("utf8");
for await (const chunk of process.stdin) input += chunk;
let decoded: unknown;
try { decoded = JSON.parse(input); } catch { decoded = undefined; }
if (!valid(decoded)) {
  process.stderr.write(JSON.stringify({ error: { type: "Inspection_Request_Refused", reason: "request needs one unique source snapshot per URI, an existing query URI, nonnegative integer positions/versions and unique explicit address routes" } }) + "\n");
  process.exitCode = 1;
} else {
  const request = decoded;
  const documents = new Map(request.documents.map(document => [document.uri, document]));
  const source = documents.get(request.uri)!;
  if (request.expectedVersion !== undefined && request.expectedVersion !== source.version) {
    process.stderr.write(JSON.stringify({ error: { type: "Inspection_Request_Refused", reason: `requested version ${request.expectedVersion}; source version is ${source.version}` } }) + "\n");
    process.exitCode = 1;
  } else {
    const routes = new Map(request.routes.map(route => [JSON.stringify([route.from, route.address]), route.to]));
    const answer = inspectDeclaration(source, request.position, {
      held: uri => documents.get(uri)?.text,
      version: uri => documents.get(uri)?.version,
      resolve(address, from) {
        const target = routes.get(JSON.stringify([from, address]));
        const found = target === undefined ? undefined : documents.get(target);
        return found === undefined ? { via: "request address table", because: `no supplied route and snapshot for ${address} from ${from}` }
          : { via: "request address table", found: { uri: found.uri, text: found.text } };
      },
    });
    process.stdout.write(JSON.stringify(answer) + "\n");
  }
}
