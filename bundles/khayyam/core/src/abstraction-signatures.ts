/* For license and copyright information please see the LEGAL file in the code repository */

import { parseUnit } from "./parse.ts";
import type { SourceResolver, Refused } from "./frontend.ts";
import { referencedTypes, typeReferenceParts, type Declaration, type Unit } from "./sr.ts";

type Resolution = { declaration: Declaration; unit: Unit } | { refusal: Refused };

function nestedTypeReferences(reference: string): string[] {
  const parts = typeReferenceParts(reference);
  return [reference, ...parts.arguments.flatMap(nestedTypeReferences)];
}

export function checkAbstractionSignatures(unit: Unit, sourceResolver: SourceResolver): Refused | undefined {
  const sources = new Map<string, Unit>([[unit.path, unit]]);

  function resolve(from: Unit, name: string, active = new Set<string>()): Resolution {
    const key = from.path + "\0" + name;
    if (active.has(key)) return { refusal: { outcome: "refuse", reason: "unresolved-type-declaration" } };
    active.add(key);
    const local = from.declarations.find(d => d.name === name && d.form !== "tp-in" && d.form !== "vr-in");
    if (local) return { declaration: local, unit: from };
    const inclusion = from.declarations.find(d => d.name === name && d.form === "tp-in");
    if (!inclusion || inclusion.form !== "tp-in") {
      return { refusal: { outcome: "refuse", reason: "unbound-type-name" } };
    }
    let target = sources.get(inclusion.path);
    if (!target) {
      const text = sourceResolver.read(inclusion.path);
      if (text === undefined) return { refusal: { outcome: "refuse", reason: "unresolved-import" } };
      const parsed = parseUnit(inclusion.path, text);
      if (!parsed.ok) return { refusal: { outcome: "refuse", reason: parsed.fault.reason, line: parsed.fault.line } };
      target = parsed.unit;
      sources.set(inclusion.path, target);
    }
    if (!target.declarations.some(d => d.name === name)) {
      return { refusal: { outcome: "refuse", reason: "name-not-declared" } };
    }
    return resolve(target, name, active);
  }

  function bindingsFor(declaration: Declaration): Set<string> {
    if (declaration.form === "tp-ab") return new Set(declaration.typeParameters ?? []);
    if (declaration.form !== "tp-mt") return new Set();
    const receiver = declaration.owner.find(p => p.name === "self") ?? declaration.owner[0];
    if (!receiver) return new Set();
    const owner = resolve(unit, typeReferenceParts(receiver.type).name);
    if ("refusal" in owner || owner.declaration.form !== "tp-ab") return new Set();
    return new Set(owner.declaration.typeParameters ?? []);
  }

  // Generic arguments are scoped to an abstraction declaration. Validate each application
  // against the declared arity; type lookup remains separate from constructing a runtime value.
  for (const declaration of unit.declarations) {
    const bindings = bindingsFor(declaration);
    for (const reference of referencedTypes(declaration)) {
      for (const application of nestedTypeReferences(reference)) {
        const parts = typeReferenceParts(application);
        if (bindings.has(parts.name)) {
          if (parts.arguments.length !== 0) {
            return { outcome: "refuse", reason: "generic-arity", line: declaration.line };
          }
          continue;
        }
        const target = resolve(unit, parts.name);
        if ("refusal" in target) return target.refusal;
        const arity = target.declaration.form === "tp-ab" ? (target.declaration.typeParameters ?? []).length : 0;
        if (parts.arguments.length !== arity) {
          return { outcome: "refuse", reason: "generic-arity", line: declaration.line };
        }
      }
    }
  }

  for (const method of unit.declarations) {
    if (method.form !== "tp-mt") continue;
    const receiver = method.owner.find(p => p.name === "self") ?? method.owner[0];
    if (!receiver) continue;
    const ownerName = typeReferenceParts(receiver.type).name;
    const owner = resolve(unit, ownerName);
    if ("refusal" in owner) return owner.refusal;
    if (owner.declaration.form !== "tp-ab") continue;
    const typeParameters = new Set(owner.declaration.typeParameters ?? []);
    for (const param of [...method.influencing, ...method.influenced]) {
      const reference = typeReferenceParts(param.type);
      if (reference.name.includes(".") || typeParameters.has(reference.name)) continue;
      const value = resolve(unit, reference.name);
      if ("refusal" in value) return value.refusal;
      if (value.declaration.form === "tp-cp") {
        return {
          outcome: "refuse",
          reason: "capsule-in-abstraction-signature",
          line: method.line,
          reference: {
            parameter: param.name,
            type: param.type,
            declarationPath: value.unit.path,
            declarationLine: value.declaration.line,
          },
        };
      }
    }
  }
  return undefined;
}
