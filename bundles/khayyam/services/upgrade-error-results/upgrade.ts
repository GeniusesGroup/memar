/* For license and copyright information please see the LEGAL file in the code repository */

import { resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { upgradeCorpus } from "./upgrade-error-results.ts";

let root = fileURLToPath(new URL("../../../../", import.meta.url));
let write = false;
const args = process.argv.slice(2);
for (let index = 0; index < args.length; index++) {
  const arg = args[index];
  if (arg === "--write") write = true;
  else if (arg === "--root" && args[index + 1] && !args[index + 1]!.startsWith("--")) {
    root = resolve(args[++index]!);
  } else {
    console.error("Usage: node upgrade.ts [--root PATH] [--write]");
    process.exit(2);
  }
}
const result = upgradeCorpus(root, write);
console.log(JSON.stringify({ written: write, ...result }, null, 2));
if (result.refused.length) process.exitCode = 1;
