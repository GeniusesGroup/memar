/* For license and copyright information please see the LEGAL file in the code repository */

import { parseUnit } from "./parse.ts";
import { readCommands, type Command } from "./body.ts";
import { checkAbstractionSignatures } from "./abstraction-signatures.ts";
import { checkCompositionKinds } from "./composition-kinds.ts";
import {
  declaredName,
  referencedTypes,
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
    for (const name of referencedTypes(declaration)) {
      if (name.includes(".")) continue;
      if (!visible.has(name)) {
        return { outcome: "refuse", reason: "unbound-type-name" };
      }
    }
    if (declaration.form === "tp-sc") {
      const commands = readCommands(declaration.body, declaration.line);
      if (!commands.ok) {
        return { outcome: "refuse", reason: commands.fault.reason, line: commands.fault.line };
      }
      const check = (body: Command[]): Refused | undefined => {
        for (const command of body) {
          if (command.form === "declare") {
            if (!command.type.includes(".") && !visible.has(command.type)) {
              return { outcome: "refuse", reason: "unbound-type-name" };
            }
          }
          if (command.form === "scope") {
            const refusal = check(command.body);
            if (refusal !== undefined) return refusal;
          }
        }
        return undefined;
      };
      const refusal = check(commands.commands);
      if (refusal !== undefined) return refusal;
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
