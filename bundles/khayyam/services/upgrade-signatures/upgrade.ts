/* For license and copyright information please see the LEGAL file in the code repository */

import { existsSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import { join, relative, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { upgradeSignatures } from "./upgrade-signatures.ts";
import { upgradeErrorResults } from "../upgrade-error-results/upgrade-error-results.ts";

const args = process.argv.slice(2);
let root = fileURLToPath(new URL("../../../../", import.meta.url));
let write = false;
for (let i = 0; i < args.length; i++) {
  if (args[i] === "--write") write = true;
  else if (args[i] === "--root" && args[i + 1]) root = resolve(args[++i]!);
  else {
    console.error("Usage: node upgrade.ts [--root PATH] [--write]");
    process.exit(2);
  }
}

const excluded = new Set([".git", "node_modules", "temp", "generated", "vendor", "build"]);
function* sources(directory: string): Generator<string> {
  if (!existsSync(directory)) return;
  for (const entry of readdirSync(directory, { withFileTypes: true })) {
    if (excluded.has(entry.name)) continue;
    const path = join(directory, entry.name);
    if (entry.isDirectory()) yield* sources(path);
    else if (entry.isFile() && entry.name.endsWith(".kh")) yield path;
  }
}

const planned: { path: string; before: string; after: string; count: number }[] = [];
const refused: { path: string; reason: string }[] = [];
for (const directory of ["modules", "modules-plugable", "bundles"]) {
  for (const path of sources(join(root, directory))) {
    const before = readFileSync(path, "utf8");
    const error = upgradeErrorResults(before);
    const result = error.refused ? error : upgradeSignatures(error.source);
    if (result.refused) {
      refused.push({ path: relative(root, path), reason: result.refused });
      continue;
    }
    const count = error.rewrites + result.rewrites;
    if (count) planned.push({ path, before, after: result.source, count });
  }
}
if (write) {
  for (const item of planned)
    if (readFileSync(item.path, "utf8") !== item.before) throw new Error("Source changed: " + item.path);
  for (const item of planned) {
    if (readFileSync(item.path, "utf8") !== item.before) throw new Error("Source changed: " + item.path);
    writeFileSync(item.path, item.after, "utf8");
  }
}
console.log(JSON.stringify({
  written: write,
  rewrites: planned.reduce((sum, item) => sum + item.count, 0),
  paths: planned.map(item => relative(root, item.path)).sort(),
  refused
}, null, 2));
if (refused.length) process.exitCode = 1;
