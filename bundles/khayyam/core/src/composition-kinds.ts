/* For license and copyright information please see the LEGAL file in the code repository */

import { parseUnit } from "./parse.ts";
import type { SourceResolver, Refused } from "./frontend.ts";
import type { Declaration, Unit } from "./sr.ts";

type Resolution = { declaration: Declaration } | { refusal: Refused };

export function checkCompositionKinds(unit: Unit, sourceResolver: SourceResolver): Refused | undefined {
  const sources = new Map<string, Unit>([[unit.path, unit]]);

  function resolve(from: Unit, name: string, active = new Set<string>()): Resolution {
    const key = from.path + "\0" + name;
    if (active.has(key)) return { refusal: { outcome: "refuse", reason: "unresolved-type-declaration" } };
    active.add(key);
    const local = from.declarations.find(d => d.name === name && d.form !== "tp-in");
    if (local) return { declaration: local };
    const inclusion = from.declarations.find(d => d.name === name && d.form === "tp-in");
    if (!inclusion || inclusion.form !== "tp-in") {
      return { refusal: { outcome: "refuse", reason: "unbound-type-name" } };
    }
    const path = sourceResolver.path?.(inclusion.path, from.path) ?? inclusion.path;
    const cacheKey = sourceResolver.path ? path : from.path + "\0" + inclusion.path;
    let target = sources.get(cacheKey);
    if (!target) {
      const text = sourceResolver.read(inclusion.path, from.path);
      if (text === undefined) return { refusal: { outcome: "refuse", reason: "unresolved-import" } };
      const parsed = parseUnit(path, text);
      if (!parsed.ok) return { refusal: { outcome: "refuse", reason: parsed.fault.reason, line: parsed.fault.line } };
      target = parsed.unit;
      sources.set(cacheKey, target);
    }
    if (!target.declarations.some(d => d.name === name)) {
      return { refusal: { outcome: "refuse", reason: "name-not-declared" } };
    }
    return resolve(target, name, active);
  }

  for (const declaration of unit.declarations) {
    if (declaration.form !== "tp-cp" && declaration.form !== "tp-ab") continue;
    const expected = declaration.form === "tp-cp" ? "tp-vr" : "tp-ab";
    const refusalReason = declaration.form === "tp-cp"
      ? "capsule-member-not-variable-type"
      : "abstraction-composition-not-abstraction";
    for (const reference of declaration.composition) {
      const name = reference.split(".").pop()!;
      const target = resolve(unit, name);
      if ("refusal" in target) return target.refusal;
      if (target.declaration.form !== expected) {
        return { outcome: "refuse", reason: refusalReason, line: declaration.line };
      }
    }
  }
  return undefined;
}
