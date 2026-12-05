/* For license and copyright information please see the LEGAL file in the code repository */

import { placeOf, type Item, type Place } from "./document-items.ts";
import type { Emitter } from "./role-emitter.ts";
import type { MethodDecl } from "../../core/src/sr.ts";

export function signatureRoles(
  declaration: MethodDecl,
  items: Item[],
  line: number,
  emitter: Emitter,
): Map<string, Place | undefined> {
  const groups = [declaration.owner, declaration.influencing, declaration.influenced];
  const bindings = new Map<string, Place | undefined>();
  for (const group of groups) {
    for (const param of group) bindings.set(param.name, undefined);
  }
  let group = -1;
  let position = 0;
  for (let at = 3; at < items.length; at += 1) {
    const item = items[at]!;
    if (item.kind === "punct" && item.text === "(") {
      group += 1;
      position = 0;
      if (group >= groups.length) break;
    } else if (item.kind === "punct" && item.text === ",") {
      position += 1;
    } else if (item.kind === "punct" && item.text === ")" && group === groups.length - 1) {
      break;
    } else if (item.kind === "ident") {
      const param = groups[group]?.[position];
      if (param && item.text === param.name && items[at + 1]?.text !== ".") {
        bindings.set(param.name, placeOf(line, item));
        emitter.resolve(item, group === 0 ? "method-owner-type" : "method-argument-type");
      }
    }
  }
  return bindings;
}
