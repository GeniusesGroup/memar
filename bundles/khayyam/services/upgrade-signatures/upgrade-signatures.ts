/* For license and copyright information please see the LEGAL file in the code repository */

import { scan, type Token } from "../../core/src/scan.ts";

export interface ValueMapping {
  type: string;
  primitive: string;
  typePath: string;
  primitivePath: string;
}

export interface SignatureUpgrade {
  source: string;
  rewrites: number;
  refused?: string;
}

export const DURATION: ValueMapping = {
  type: "Duration",
  primitive: "duration",
  typePath: "modules/time/duration/protocol/duration.kh",
  primitivePath: "modules/time/duration/primitive/duration.kh",
};

export const TIME_POINT: ValueMapping = {
  type: "Time_Point",
  primitive: "time_point",
  typePath: "modules/time/time_point/protocol/time-point.kh",
  primitivePath: "modules/time/time_point/primitive/time-point.kh",
};

export interface UpgradeSignaturesRequest {
  GetSource(): string;
}

export class UpgradeSignaturesResponse {
  private readonly source: string;

  constructor(source: string) {
    this.source = source;
  }

  GetSource(): string {
    return this.source;
  }
}

export class Upgrade_Signatures {
  GetServiceIdentifier(): string {
    return "upgrade-signatures";
  }

  Invoke(request: UpgradeSignaturesRequest): [UpgradeSignaturesResponse | null, Error | null] {
    try {
      const result = upgradeSignatures(request.GetSource());
      if (result.refused) return [null, new Error(result.refused)];
      return [new UpgradeSignaturesResponse(result.source), null];
    } catch (error) {
      return [null, error instanceof Error ? error : new Error(String(error))];
    }
  }

  HandleIncoming(_socket: unknown, request: UpgradeSignaturesRequest): [UpgradeSignaturesResponse | null, Error | null] {
    return this.Invoke(request);
  }
}

interface Edit {
  start: number;
  end: number;
  text: string;
}

function matches(token: Token | undefined, kind: Token["kind"], text: string): boolean {
  return token?.kind === kind && token.text === text;
}

function group(tokens: readonly Token[], start: number, open: string, close: string): number | undefined {
  if (!matches(tokens[start], "punct", open)) return undefined;
  let depth = 1;
  for (let i = start + 1; i < tokens.length; i++) {
    if (matches(tokens[i], "punct", open)) depth++;
    if (matches(tokens[i], "punct", close)) depth--;
    if (!depth) return i;
  }
  return undefined;
}

/** Replace named method parameters with explicitly mapped domain value primitives.
 * A body that refers to the old parameter name is left for a semantic migration.
 */
export function upgradeSignatures(source: string, mappings: readonly ValueMapping[] = [TIME_POINT, DURATION]): SignatureUpgrade {
  const unchanged = { source, rewrites: 0 };
  if (!mappings.some(m => source.includes(m.type))) return unchanged;
  const scanned = scan(source);
  if (!scanned.ok) return { ...unchanged, refused: "unterminated source" };
  const tokens = scanned.tokens.filter(t => t.kind !== "newline");
  const starts = [0];
  for (let i = 0; i < source.length; i++) if (source[i] === "\n") starts.push(i + 1);
  const position = (t: Token) => starts[t.line - 1]! + t.column - 1;
  const edits: Edit[] = [];
  const used = new Map<ValueMapping, Set<Token>>();
  for (let i = 0; i < tokens.length; i++) {
    if (!matches(tokens[i], "ident", "tp") || !matches(tokens[i + 2], "ident", "mt")) continue;
    const owner = group(tokens, i + 3, "(", ")");
    const input = owner === undefined ? undefined : group(tokens, owner + 1, "(", ")");
    const output = input === undefined ? undefined : group(tokens, input + 1, "(", ")");
    if (owner === undefined || input === undefined || output === undefined) continue;
    const bodyStart = output + 1;
    const hasBody = matches(tokens[bodyStart], "punct", "{");
    const bodyEnd = hasBody ? group(tokens, bodyStart, "{", "}") : undefined;
    if (hasBody && bodyEnd === undefined) continue;
    const groups = [[owner + 2, input], [input + 2, output]];
    const parameters = new Map<string, number>();
    const types = new Map<string, number>();
    for (const [start, end] of groups) {
      for (let n = start!; n < end!; n++) {
        const name = tokens[n], type = tokens[n + 1];
        if (name?.kind !== "ident" || (n !== start && !matches(tokens[n - 1], "punct", ","))) continue;
        parameters.set(name.text, (parameters.get(name.text) ?? 0) + 1);
        if (type?.kind === "ident" && (n + 2 === end || matches(tokens[n + 2], "punct", ",")))
          types.set(type.text, (types.get(type.text) ?? 0) + 1);
      }
    }
    for (const [start, end] of groups) {
      for (let n = start!; n + 1 < end!; n++) {
        const name = tokens[n], type = tokens[n + 1];
        if (name?.kind !== "ident" || type?.kind !== "ident") continue;
        if (n !== start && !matches(tokens[n - 1], "punct", ",")) continue;
        if (n + 2 !== end && !matches(tokens[n + 2], "punct", ",")) continue;
        const mapping = mappings.find(m => m.type === type.text);
        if (!mapping || (types.get(type.text) ?? 0) > 1 || parameters.has(mapping.primitive)) continue;
        const a = position(name), b = position(type) + type.text.length;
        if (!/^[\p{L}_][\p{L}\p{Nd}_-]*[ \t]+[\p{L}_][\p{L}\p{Nd}_-]*$/u.test(source.slice(a, b))) continue;
        if (bodyEnd !== undefined && tokens.slice(bodyStart + 1, bodyEnd).some(t => t.kind === "ident" && t.text === name.text)) continue;
        if (scanned.faults.some(f => f.line === name.line)) continue;
        edits.push({ start: a, end: b, text: mapping.primitive });
        const set = used.get(mapping) ?? new Set<Token>();
        set.add(type);
        used.set(mapping, set);
        n++;
      }
    }
  }
  if (!edits.length) return unchanged;
  const rewrites = edits.length;
  const newline = source.includes("\r\n") ? "\r\n" : "\n";
  for (const [mapping, replaced] of used) {
    const declarations: { name: Token; form: Token | undefined; path: Token | undefined }[] = [];
    for (let i = 0; i < tokens.length; i++) {
      if (matches(tokens[i], "ident", "tp") && tokens[i + 1]?.kind === "ident")
        declarations.push({ name: tokens[i + 1]!, form: tokens[i + 2], path: tokens[i + 3] });
    }
    const typeImports = declarations.filter(d => d.name.text === mapping.type);
    const primitiveImports = declarations.filter(d => d.name.text === mapping.primitive);
    if (typeImports.length !== 1 || !matches(typeImports[0]?.form, "ident", "in") ||
        !matches(typeImports[0]?.path, "string", mapping.typePath))
      return { ...unchanged, refused: "missing or conflicting type import: " + mapping.type };
    if (primitiveImports.length > 1 || primitiveImports.some(d =>
      !matches(d.form, "ident", "in") || !matches(d.path, "string", mapping.primitivePath)))
      return { ...unchanged, refused: "conflicting primitive: " + mapping.primitive };
    const declaration = typeImports[0]!;
    const start = starts[declaration.name.line - 1]!;
    const next = source.indexOf("\n", start);
    const end = next < 0 ? source.length : next + 1;
    const line = source.slice(start, end);
    if (!/^[ \t]*tp [\w-]+ in "[^"\r\n]+"[ \t]*(?:\r?\n)?$/.test(line))
      return { ...unchanged, refused: "type import shares a line with other source" };
    const stillUsed = tokens.some(t => t.kind === "ident" && t.text === mapping.type &&
      t !== declaration.name && !replaced.has(t));
    const replacement = 'tp ' + mapping.primitive + ' in "' + mapping.primitivePath + '"';
    let importText = stillUsed ? line : "";
    if (!primitiveImports.length) {
      if (importText && !importText.endsWith("\n")) importText += newline;
      importText += replacement + newline;
    }
    edits.push({ start, end, text: importText });
  }
  let result = source;
  for (const edit of edits.sort((a, b) => b.start - a.start))
    result = result.slice(0, edit.start) + edit.text + result.slice(edit.end);
  return { source: result, rewrites };
}
