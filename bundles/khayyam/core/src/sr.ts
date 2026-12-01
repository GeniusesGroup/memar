/* For license and copyright information please see the LEGAL file in the code repository */

export type Subtype = "in" | "cp" | "mt" | "ab" | "sc" | "vr";

export interface Fault {
  reason: RefusalReason;
  line: number;
  column: number;
  length: number;
  text: string;
  extent: "line" | "declaration" | "file";
  because?: Fault;
}

export interface TypeInclude {
  form: "tp-in";
  name: string;
  line: number;
  path: string;
}

export interface CapsuleDecl {
  form: "tp-cp";
  name: string;
  line: number;
  composition: string[];
}

export interface AbstractionDecl {
  form: "tp-ab";
  name: string;
  line: number;
  typeParameters?: string[];
  composition: string[];
}

export interface Param {
  name: string;
  type: string;
}

export interface MethodDecl {
  form: "tp-mt";
  name: string;
  line: number;
  owner: Param[];
  influencing: Param[];
  influenced: Param[];
  body: string | null;
}

export interface ScopeDecl {
  form: "tp-sc";
  name: string;
  line: number;
  body: string | null;
}

export interface VariableTypeDecl {
  form: "tp-vr";
  name: string;
  line: number;
  parent: string;
}

export type Declaration =
  | TypeInclude
  | CapsuleDecl
  | AbstractionDecl
  | MethodDecl
  | ScopeDecl
  | VariableTypeDecl;

export interface Unit {
  path: string;
  declarations: Declaration[];
}

export type RefusalReason =
  | "declaration-form"
  | "missing-subtype"
  | "keyword-as-identifier"
  | "semicolon"
  | "scope-placement"
  | "unterminated-string"
  | "unterminated-block-comment"
  | "unexpected-character"
  | "unbalanced-block"
  | "unresolved-import"
  | "name-not-declared"
  | "unbound-type-name"
  | "capsule-member-not-variable-type"
  | "abstraction-composition-not-abstraction"
  | "capsule-in-abstraction-signature"
  | "unresolved-type-declaration"
  | "generic-arity";

export function declaredName(declaration: Declaration): string {
  return declaration.name;
}

export function declarationKind(_declaration: Declaration): "tp" {
  return "tp";
}

export function typeReferenceParts(reference: string): { name: string; arguments: string[] } {
  const open = reference.indexOf("[");
  if (open < 0) return { name: reference, arguments: [] };
  const name = reference.slice(0, open);
  const arguments_: string[] = [];
  let depth = 0;
  let start = open + 1;
  for (let index = open + 1; index < reference.length; index += 1) {
    const character = reference[index]!;
    if (character === "[") depth += 1;
    else if (character === "]") {
      if (depth === 0) {
        arguments_.push(reference.slice(start, index));
        return { name, arguments: arguments_ };
      }
      depth -= 1;
    } else if (character === "," && depth === 0) {
      arguments_.push(reference.slice(start, index));
      start = index + 1;
    }
  }
  return { name: reference, arguments: [] };
}

export function typeReferenceNames(reference: string): string[] {
  const { name, arguments: arguments_ } = typeReferenceParts(reference);
  return [name, ...arguments_.flatMap(typeReferenceNames)];
}

export function referencedTypes(declaration: Declaration): string[] {
  switch (declaration.form) {
    case "tp-cp":
      return declaration.composition;
    case "tp-ab":
      return declaration.composition;
    case "tp-vr":
      return [declaration.parent];
    case "tp-mt":
      return [
        ...declaration.owner.map((param) => param.type),
        ...declaration.influencing.map((param) => param.type),
        ...declaration.influenced.map((param) => param.type),
      ];
    default:
      return [];
  }
}
