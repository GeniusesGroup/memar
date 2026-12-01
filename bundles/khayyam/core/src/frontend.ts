/* For license and copyright information please see the LEGAL file in the code repository */

import { parseUnit } from "./parse.ts";
import { checkAbstractionSignatures } from "./abstraction-signatures.ts";
import { checkCompositionKinds } from "./composition-kinds.ts";
import {
  declaredName,
  referencedTypes,
  typeReferenceParts,
  typeReferenceNames,

  type Declaration,
  type RefusalReason,
  type Unit,
} from "./sr.ts";

export interface SourceResolver {
  read(uri: string, from?: string): string | undefined;
  path?(uri: string, from?: string): string;
}

export interface Accepted {
  outcome: "accept";
  unit: Unit;
}

export interface Refused {
  outcome: "refuse";
  reason: RefusalReason;
  line?: number;
  reference?: {
    parameter: string;
    type: string;
    declarationPath: string;
    declarationLine: number;
  };
}

export type Analysis = Accepted | Refused;

function findDeclaration(unit: Unit, name: string): Declaration | undefined {
  return unit.declarations.find(
    (declaration) => declaredName(declaration) === name,
  );
}

export function visibleNames(
  unit: Unit,
  sourceResolver: SourceResolver,
): { visible: Map<string, "tp">; refusal?: Refused } {
  const visible = new Map<string, "tp">();

  for (const declaration of unit.declarations) {
    if (declaration.form === "tp-in") {
      const source = sourceResolver.read(declaration.path, unit.path);
      if (source === undefined) return { visible, refusal: { outcome: "refuse", reason: "unresolved-import" } };
      const path = sourceResolver.path?.(declaration.path, unit.path) ?? declaration.path;
      const parsed = parseUnit(path, source);
      if (!parsed.ok) {
        return { visible, refusal: { outcome: "refuse", reason: parsed.fault.reason, line: parsed.fault.line } };
      }
      const target = findDeclaration(parsed.unit, declaration.name);
      if (target === undefined) {
        return { visible, refusal: { outcome: "refuse", reason: "name-not-declared" } };
      }
      visible.set(declaration.name, "tp");
    }
  }

  for (const declaration of unit.declarations) {
    if (declaration.form !== "tp-in") {
      visible.set(declaredName(declaration), "tp");
    }
  }

  return { visible };
}

function analyzeImports(
  unit: Unit,
  sourceResolver: SourceResolver,
): Refused | undefined {
  const { visible, refusal } = visibleNames(unit, sourceResolver);
  if (refusal) return refusal;

  for (const declaration of unit.declarations) {
    const bindings = new Set<string>();
    if (declaration.form === "tp-ab") {
      for (const parameter of declaration.typeParameters ?? []) bindings.add(parameter);
    } else if (declaration.form === "tp-mt") {
      const receiver = declaration.owner.find((parameter) => parameter.name === "self") ?? declaration.owner[0];
      if (receiver) {
        const ownerName = typeReferenceParts(receiver.type).name;
        const owner = unit.declarations.find((candidate) => candidate.form === "tp-ab" && candidate.name === ownerName);
        if (owner?.form === "tp-ab") {
          for (const parameter of owner.typeParameters ?? []) bindings.add(parameter);
        }
      }
    }
    for (const reference of referencedTypes(declaration)) {
      for (const name of typeReferenceNames(reference)) {
        if (name.includes(".") || bindings.has(name)) continue;
        if (!visible.has(name)) {
          return { outcome: "refuse", reason: "unbound-type-name" };
        }
      }
    }
  }

  return undefined;
}

export function analyze(
  uri: string,
  source: string,
  sourceResolver: SourceResolver,
): Analysis {
  const parsed = parseUnit(uri, source);
  if (!parsed.ok) {
    return { outcome: "refuse", reason: parsed.fault.reason, line: parsed.fault.line };
  }
  const refused = analyzeImports(parsed.unit, sourceResolver);
  if (refused) return refused;
  const compositionRefused = checkCompositionKinds(parsed.unit, sourceResolver);
  if (compositionRefused) return compositionRefused;
  const signatureRefused = checkAbstractionSignatures(parsed.unit, sourceResolver);
  if (signatureRefused) return signatureRefused;
  return { outcome: "accept", unit: parsed.unit };
}
