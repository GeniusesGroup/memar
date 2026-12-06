/* For license and copyright information please see the LEGAL file in the code repository */

// Rewrite_Inclusion_URI: given an old inclusion URI and a new one, rewrite every
// `tp Name in "…"` path in `.kh` units that depends on the old URI so it names the new.
// Declaration-rename rewrites names and never the path; this service is the complementary
// act. Text Retarget_URI is not this service's home. Storage access lives in the helpers
// below so a later memory-adapter cutover is local (rewrite-uses-memory-adapter).

import { readdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { join, relative, resolve } from "node:path";

import { readUnit } from "../../core/src/reader.ts";
import { scan } from "../../core/src/scan.ts";

export class RewriteInclusionUriRefused extends Error {
  constructor(message: string) {
    super(message);
    this.name = "RewriteInclusionUriRefused";
  }
}

export interface RewriteOptions {
  root: string;
  unit: string;
  values?: readonly string[];
  excludes?: readonly string[];
  old: string;
  to: string;
  write?: boolean;
}

export interface RewriteSite {
  path: string;
  line: number;
  column: number;
  length: number;
  from: string;
  to: string;
}

export interface RewriteSummary {
  rule: "rewrite-inclusion-uri";
  old: string;
  to: string;
  files: number;
  dependents: number;
  rewrites: number;
  sites: RewriteSite[];
  written: boolean;
}

/** Segment-bounded dependency: exact old, or old as a path prefix ending at `/`. */
export function matchesInclusionUri(path: string, oldUri: string): boolean {
  if (oldUri.length === 0) return false;
  return path === oldUri || path.startsWith(`${oldUri}/`);
}

/** Replace the matched old prefix with `newUri`, or null when the path does not depend. */
export function retargetInclusionUri(path: string, oldUri: string, newUri: string): string | null {
  if (!matchesInclusionUri(path, oldUri)) return null;
  if (path === oldUri) return newUri;
  return `${newUri}${path.slice(oldUri.length)}`;
}

function collectUnits(
  root: string,
  unit: string,
  values: readonly string[],
  excludes: readonly string[],
): string[] {
  const found = new Set<string>();
  for (const value of values.length === 0 ? ["modules"] : values) {
    const path = resolve(root, value);
    for (const candidate of unitsUnder(path, unit)) {
      const relativePath = relative(root, candidate).replaceAll("\\", "/");
      if (excludes.some((prefix) => relativePath.startsWith(prefix))) continue;
      found.add(relativePath);
    }
  }
  return [...found].sort();
}

function unitsUnder(path: string, unit: string): string[] {
  let stats;
  try {
    stats = statSync(path);
  } catch {
    return [];
  }
  if (stats.isFile()) return path.endsWith(unit) ? [path] : [];
  if (!stats.isDirectory()) return [];
  const found: string[] = [];
  for (const entry of readdirSync(path, { withFileTypes: true })) {
    const child = join(path, entry.name);
    if (entry.isDirectory()) found.push(...unitsUnder(child, unit));
    else if (entry.name.endsWith(unit)) found.push(child);
  }
  return found.sort();
}

function lineOffsets(text: string): number[] {
  const offsets = [0];
  for (let index = 0; index < text.length; index += 1) {
    if (text[index] === "\n") offsets.push(index + 1);
  }
  return offsets;
}

function sitesInUnit(
  relativePath: string,
  source: string,
  oldUri: string,
  newUri: string,
): RewriteSite[] {
  const read = readUnit(relativePath, source);
  const tokens = scan(source).tokens;
  const sites: RewriteSite[] = [];
  for (const declaration of read.unit.declarations) {
    if (declaration.form !== "tp-in") continue;
    const next = retargetInclusionUri(declaration.path, oldUri, newUri);
    if (next === null) continue;
    const token = tokens.find(
      (entry) =>
        entry.kind === "string" &&
        entry.line === declaration.line &&
        entry.text === declaration.path,
    );
    if (token === undefined) continue;
    sites.push({
      path: relativePath,
      line: declaration.line,
      column: token.column,
      length: declaration.path.length,
      from: declaration.path,
      to: next,
    });
  }
  return sites;
}

function applySites(text: string, sites: readonly RewriteSite[]): string {
  const offsets = lineOffsets(text);
  const ordered = [...sites].sort((left, right) =>
    left.line === right.line ? right.column - left.column : right.line - left.line,
  );
  let next = text;
  for (const site of ordered) {
    const start = offsets[site.line - 1]! + site.column - 1;
    const held = next.slice(start, start + site.length);
    if (held !== site.from) {
      throw new RewriteInclusionUriRefused(
        `refused: site at ${site.path}:${site.line}:${site.column} held ${JSON.stringify(held)}, expected ${JSON.stringify(site.from)}`,
      );
    }
    next = next.slice(0, start) + site.to + next.slice(start + site.length);
  }
  return next;
}

export function rewriteInclusionUri(options: RewriteOptions): RewriteSummary {
  const oldUri = options.old;
  const newUri = options.to;
  if (oldUri.length === 0) {
    throw new RewriteInclusionUriRefused("refused: old inclusion URI is empty");
  }
  if (newUri.length === 0) {
    throw new RewriteInclusionUriRefused("refused: new inclusion URI is empty");
  }
  if (oldUri === newUri) {
    throw new RewriteInclusionUriRefused("refused: old and new inclusion URIs are identical");
  }

  const paths = collectUnits(
    options.root,
    options.unit,
    options.values ?? [],
    options.excludes ?? [],
  );
  const sites: RewriteSite[] = [];
  const byFile = new Map<string, RewriteSite[]>();
  for (const path of paths) {
    let source = "";
    try {
      source = readFileSync(join(options.root, path), "utf8");
    } catch {
      continue;
    }
    const found = sitesInUnit(path, source, oldUri, newUri);
    if (found.length === 0) continue;
    sites.push(...found);
    byFile.set(path, found);
  }

  const written = options.write === true;
  if (written) {
    for (const [path, fileSites] of byFile) {
      const absolute = join(options.root, path);
      const source = readFileSync(absolute, "utf8");
      writeFileSync(absolute, applySites(source, fileSites), "utf8");
    }
  }

  return {
    rule: "rewrite-inclusion-uri",
    old: oldUri,
    to: newUri,
    files: paths.length,
    dependents: byFile.size,
    rewrites: sites.length,
    sites,
    written,
  };
}
