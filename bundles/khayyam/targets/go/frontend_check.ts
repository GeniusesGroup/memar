// Runs the Khayyam frontend (M1, core/src/frontend.ts) over a list of files for
// abstraction_bridge.py transfer. Usage: node frontend_check.ts REQUEST.json
// REQUEST is {"sources": {uri: text}, "uris": [source URI],
// "overrides": {uri: text}}; overrides are checked before anything is written.
// Prints {uri: outcome} as JSON.
import { readFileSync } from "node:fs";

import { analyze, type SourceResolver } from "../../core/src/frontend.ts";

interface Request {
  sources: Record<string, string>;
  uris: string[];
  overrides: Record<string, string>;
}

const request = JSON.parse(readFileSync(process.argv[2]!, "utf8")) as Request;

const sourceResolver: SourceResolver = {
  read: (uri) => {
    if (Object.hasOwn(request.overrides, uri)) return request.overrides[uri];
    return Object.hasOwn(request.sources, uri) ? request.sources[uri] : undefined;
  },
};

const outcomes: Record<string, { outcome: string; reason?: string; line?: number }> = {};
for (const uri of request.uris) {
  const source = sourceResolver.read(uri);
  if (source === undefined) {
    outcomes[uri] = { outcome: "missing" };
    continue;
  }
  const result = analyze(uri, source, sourceResolver);
  outcomes[uri] =
    result.outcome === "accept"
      ? { outcome: "accept" }
      : { outcome: "refuse", reason: result.reason, line: result.line };
}
process.stdout.write(JSON.stringify(outcomes));
