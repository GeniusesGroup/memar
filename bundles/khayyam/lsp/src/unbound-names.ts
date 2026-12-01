import { readUnit } from "../../core/src/parse.ts";
import { referencePlaces } from "../../core/src/references.ts";
import { declaredName, referencedTypes, type Declaration } from "../../core/src/sr.ts";

export interface UnboundName {
  name: string;
  line: number;
  character: number;
  length: number;
}

export function unboundNameFindings(source: string): UnboundName[] {
  const unit = readUnit("document.kh", source).unit;
  const visible = new Set(unit.declarations.map(declaredName));
  const findings: UnboundName[] = [];
  for (const declaration of unit.declarations) {
    if (!namesTypes(declaration.form)) continue;
    const unbound = unboundIn(declaration, visible);
    if (unbound.size === 0) continue;
    for (const place of referencePlaces(source, declaration)) {
      if (!unbound.has(place.text)) continue;
      findings.push({
        name: place.text,
        line: place.line,
        character: place.column - 1,
        length: place.length,
      });
    }
  }
  return findings;
}

function namesTypes(form: Declaration["form"]): boolean {
  return form === "tp-vr" || form === "tp-mt" || form === "tp-ab" || form === "tp-cp";
}

function unboundIn(declaration: Declaration, visible: Set<string>): Set<string> {
  const unbound = new Set<string>();
  for (const reference of referencedTypes(declaration)) {
    if (reference.includes(".")) continue;
    if (!visible.has(reference)) unbound.add(reference);
  }
  return unbound;
}
