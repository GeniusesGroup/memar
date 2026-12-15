/* For license and copyright information please see the LEGAL file in the code repository */

import { existsSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import { join, relative, resolve } from "node:path";
import { scan, type Token } from "../../core/src/scan.ts";

const ERROR_PATH = "modules/process/error/protocol/error.kh";
const ERR_PATH = "modules/process/error/primitive/err.kh";
const ERR_IMPORT = 'tp err in "' + ERR_PATH + '"';

export interface Upgrade {
  source: string;
  rewrites: number;
  refused?: string;
}

interface Edit {
  start: number;
  end: number;
  text: string;
}

function offsets(source: string): number[] {
  const starts = [0];
  for (let i = 0; i < source.length; i++) {
    if (source[i] === "\n") starts.push(i + 1);
  }
  return starts;
}

function position(token: Token, starts: readonly number[]): number {
  return starts[token.line - 1]! + token.column - 1;
}

function is(token: Token | undefined, kind: Token["kind"], text: string): boolean {
  return token?.kind === kind && token.text === text;
}

function group(tokens: readonly Token[], start: number): { end: number; members: Token[] } | null {
  if (!is(tokens[start], "punct", "(")) return null;
  let depth = 1;
  const members: Token[] = [];
  for (let i = start + 1; i < tokens.length; i++) {
    const token = tokens[i]!;
    if (is(token, "punct", "(")) depth++;
    if (is(token, "punct", ")")) depth--;
    if (depth === 0) return { end: i + 1, members };
    members.push(token);
  }
  return null;
}

/** Upgrade named Error results in method signatures. Preserve all other source bytes. */
export function upgradeErrorResults(source: string): Upgrade {
  if (!/\b(?:e|err|error)[ \t]+Error\b/.test(source)) return { source, rewrites: 0 };
  const scanned = scan(source);
  const tokens = scanned.tokens.filter((token) => token.kind !== "newline");
  const starts = offsets(source);
  const edits: Edit[] = [];
  const replacedErrors = new Set<Token>();
  let conflictingParameter = false;
  for (let i = 0; i < tokens.length; i++) {
    if (!is(tokens[i], "ident", "tp") || !is(tokens[i + 2], "ident", "mt")) continue;
    const owner = group(tokens, i + 3);
    const input = owner && group(tokens, owner.end);
    const output = input && group(tokens, input.end);
    if (!owner || !input || !output) continue;
    for (const members of [owner.members, input.members, output.members]) {
      for (let n = 0; n < members.length; n++) {
        if (is(members[n], "ident", "err") &&
            (n === 0 || is(members[n - 1], "punct", ",")) &&
            members[n + 1]?.kind === "ident" &&
            !(members === output.members && is(members[n + 1], "ident", "Error"))) conflictingParameter = true;
      }
    }
    let count = 0;
    for (let n = 0; n < output.members.length; n++) {
      const first = output.members[n], second = output.members[n + 1];
      if (!first || !second || first.kind !== "ident" || !["e", "err", "error"].includes(first.text) || !is(second, "ident", "Error")) continue;
      if (n !== 0 && !is(output.members[n - 1], "punct", ",")) continue;
      if (n + 2 < output.members.length && !is(output.members[n + 2], "punct", ",")) continue;
      const start = position(first, starts), end = position(second, starts) + second.text.length;
      if (!/^(?:e|err|error)[ \t]+Error$/.test(source.slice(start, end))) continue;
      edits.push({ start, end, text: "err" });
      replacedErrors.add(second);
      count++;
    }
    if (count > 1) return { source, rewrites: 0, refused: "multiple named Error results in one method" };
  }
  if (edits.length === 0) return { source, rewrites: 0 };
  if (!scanned.ok || scanned.faults.length > 0) {
    return { source, rewrites: 0, refused: "source has scanner faults" };
  }
  if (conflictingParameter) return { source, rewrites: 0, refused: "a method already names a parameter err" };

  let errorImport: { name: Token; start: number; end: number } | undefined;
  let hasErrImport = false;
  for (let i = 0; i < tokens.length; i++) {
    if (!is(tokens[i], "ident", "tp")) continue;
    const name = tokens[i + 1], form = tokens[i + 2], path = tokens[i + 3];
    if (is(name, "ident", "err")) {
      if (!is(form, "ident", "in") || !is(path, "string", ERR_PATH) || hasErrImport) {
        return { source, rewrites: 0, refused: "conflicting err declaration" };
      }
      hasErrImport = true;
    }
    if (is(name, "ident", "Error") && is(form, "ident", "in")) {
      if (!is(path, "string", ERROR_PATH) || errorImport) {
        return { source, rewrites: 0, refused: "conflicting Error import" };
      }
      const start = starts[tokens[i]!.line - 1]!;
      const end = source.indexOf("\n", start);
      const lineEnd = end < 0 ? source.length : end + 1;
      const line = source.slice(start, lineEnd);
      if (!/^[ \t]*tp Error in "modules\/process\/error\/protocol\/error\.kh"[ \t]*(?:\r?\n)?$/.test(line)) {
        return { source, rewrites: 0, refused: "Error import shares a line with other source" };
      }
      errorImport = { name: name!, start, end: lineEnd };
    }
  }
  if (!errorImport) return { source, rewrites: 0, refused: "canonical Error import is missing" };
  const stillUsesError = tokens.some((token) =>
    is(token, "ident", "Error") && token !== errorImport!.name && !replacedErrors.has(token));
  const newline = source.includes("\r\n") ? "\r\n" : "\n";
  const originalImport = source.slice(errorImport.start, errorImport.end);
  const indent = originalImport.match(/^[ \t]*/)?.[0] ?? "";
  const ending = originalImport.endsWith("\r\n") ? "\r\n" : originalImport.endsWith("\n") ? "\n" : "";
  let importText = stillUsesError ? originalImport : "";
  if (!hasErrImport) {
    if (importText && !ending) importText += newline;
    importText += indent + ERR_IMPORT + (ending || (stillUsesError ? "" : newline));
  }
  edits.push({ start: errorImport.start, end: errorImport.end, text: importText });
  let result = source;
  for (const edit of edits.sort((a, b) => b.start - a.start)) {
    result = result.slice(0, edit.start) + edit.text + result.slice(edit.end);
  }
  return { source: result, rewrites: replacedErrors.size };
}

const EXCLUDED = new Set([".git", "node_modules", "temp", "generated", "vendor", "__pycache__"]);

function units(root: string, directory: string): string[] {
  const found: string[] = [];
  for (const entry of readdirSync(directory, { withFileTypes: true })) {
    if (EXCLUDED.has(entry.name)) continue;
    const path = join(directory, entry.name);
    if (entry.isDirectory()) found.push(...units(root, path));
    else if (entry.isFile() && entry.name.endsWith(".kh")) found.push(relative(root, path));
  }
  return found.sort();
}

export function upgradeCorpus(root: string, write = false): {
  filesChanged: number;
  rewrites: number;
  refused: { path: string; reason: string }[];
  paths: string[];
} {
  root = resolve(root);
  const paths: string[] = [];
  const refused: { path: string; reason: string }[] = [];
  const planned: { path: string; before: string; after: string }[] = [];
  let rewrites = 0;
  for (const directory of ["modules", "modules-plugable", "bundles"]) {
    const base = join(root, directory);
    if (!existsSync(base)) continue;
    for (const path of units(root, base)) {
      const absolute = join(root, path);
      const source = readFileSync(absolute, "utf8");
      const result = upgradeErrorResults(source);
      if (result.refused) refused.push({ path, reason: result.refused });
      if (result.rewrites === 0) continue;
      paths.push(path);
      rewrites += result.rewrites;
      planned.push({ path: absolute, before: source, after: result.source });
    }
  }
  if (write) {
    for (const item of planned) {
      if (readFileSync(item.path, "utf8") !== item.before) {
        throw new Error("Source changed during upgrade: " + item.path);
      }
    }
    for (const item of planned) {
      if (readFileSync(item.path, "utf8") !== item.before) {
        throw new Error("Source changed during upgrade: " + item.path);
      }
      writeFileSync(item.path, item.after, "utf8");
    }
  }
  return { filesChanged: paths.length, rewrites, refused, paths };
}
