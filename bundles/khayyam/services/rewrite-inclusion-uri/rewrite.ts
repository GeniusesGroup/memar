/* For license and copyright information please see the LEGAL file in the code repository */

// Invocation for Rewrite_Inclusion_URI:
// `node rewrite-inclusion-uri/rewrite.ts --old OLD --to NEW [--write] [--root PATH]
// [--exclude PREFIX] [paths…]`.
// Same carve-out as declaration-rename: developer-side corpus tooling, not a product face.

import { resolve } from "node:path";
import { fileURLToPath } from "node:url";

import {
  RewriteInclusionUriRefused,
  rewriteInclusionUri,
  type RewriteSummary,
} from "./rewrite-inclusion-uri.ts";

const EXCLUDES: readonly string[] = ["bundles/khayyam/"];
const REPOSITORY = resolve(fileURLToPath(import.meta.url), "../../../../..");

function printSummary(summary: RewriteSummary): void {
  console.log(JSON.stringify(summary, null, 2));
}

function run(argv: string[]): number {
  let old = "";
  let to = "";
  let write = false;
  let root = REPOSITORY;
  const excludes = [...EXCLUDES];
  const values: string[] = [];
  for (let index = 0; index < argv.length; index += 1) {
    const arg = argv[index]!;
    if (arg === "--old") {
      old = argv[++index] ?? "";
      continue;
    }
    if (arg === "--to") {
      to = argv[++index] ?? "";
      continue;
    }
    if (arg === "--write") {
      write = true;
      continue;
    }
    if (arg === "--root") {
      root = resolve(argv[++index] ?? root);
      continue;
    }
    if (arg === "--exclude") {
      excludes.push(argv[++index] ?? "");
      continue;
    }
    if (arg.startsWith("-")) {
      console.error(`unknown flag: ${arg}`);
      return 2;
    }
    values.push(arg);
  }
  if (old.length === 0 || to.length === 0) {
    console.error("usage: --old OLD --to NEW [--write] [--root PATH] [--exclude PREFIX] [paths…]");
    return 2;
  }
  try {
    const summary = rewriteInclusionUri({
      root,
      unit: ".kh",
      values: values.length === 0 ? ["modules", "modules-plugable", "bundles"] : values,
      excludes,
      old,
      to,
      write,
    });
    printSummary(summary);
    return 0;
  } catch (error) {
    if (error instanceof RewriteInclusionUriRefused) {
      console.error(error.message);
      return 1;
    }
    throw error;
  }
}

process.exitCode = run(process.argv.slice(2));
