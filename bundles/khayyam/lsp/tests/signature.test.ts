/* For license and copyright information please see the LEGAL file in the code repository */

import assert from "node:assert/strict";
import test from "node:test";

import { bindingsIn } from "../src/binding-table.ts";
import { itemsOnLine } from "../src/document-items.ts";
import { emitterInto, type SemanticToken } from "../src/role-emitter.ts";
import { signatureRoles } from "../src/signature-roles.ts";
import { semanticRoles } from "../src/semantic.ts";
import { readUnit } from "../../core/src/parse.ts";
import type { MethodDecl } from "../../core/src/sr.ts";

// Direct Type references retain their declaration roles in Method signatures.

test("a type keeps its own role where a signature names it", () => {
  // A role names what an identifier IS, never where it appears, so an included type
  // named in a signature is still an included type and a type declared here is still
  // its own category. The position roles are what a renderer says for a name the
  // file does not bind, and so are only the answer for an unbound one.
  const source = [
    'tp Duration in "modules/time/duration"',
    "tp Timer ab",
    "tp Set mt (Timer) (Duration) () {",
    "}",
    "tp Free mt (Missing) (Unknown) () {",
    "}",
    "",
  ].join("\n");
  const rolesOf = (text: string) =>
    semanticRoles(source)
      .filter((token) => token.text === text)
      .map((token) => token.role);
  assert.deepEqual(rolesOf("Duration"), ["included-type", "included-type"]);
  assert.deepEqual(rolesOf("Timer"), ["abstraction", "abstraction"]);
  assert.deepEqual(rolesOf("Missing"), ["method-owner-type"]);
  assert.deepEqual(rolesOf("Unknown"), ["method-argument-type"]);
});

/** One signature, with every case it has to tell apart: a type this file declares in
 *  the owner slot, a type that arrived by an inclusion as a parameter's type, a
 *  parameter, and a type nothing here declares. */
const SOURCE = [
  'tp Duration in "modules/time/duration"',
  "tp Timer ab",
  "tp Set mt (Timer) (Duration) (Error) {}",
  "",
].join("\n");
const ITEMS = itemsOnLine(SOURCE).get(2)!;
const DECLARATIONS = readUnit("document.kh", SOURCE).unit.declarations;
const METHOD = DECLARATIONS.find((declaration) => declaration.form === "tp-mt") as MethodDecl;

/** One signature walked, and the tokens it answered with. */
function answered(): { tokens: SemanticToken[] } {
  const tokens: SemanticToken[] = [];
  const emitter = emitterInto(tokens, 2, bindingsIn(DECLARATIONS, itemsOnLine(SOURCE)));
  signatureRoles(METHOD, ITEMS, emitter);
  return { tokens };
}

test("all three groups highlight direct Type references", () => {
  const { tokens } = answered();
  assert.deepEqual(
    tokens.map((token) => `${token.text}:${token.role}`),
    ["Timer:abstraction", "Duration:included-type", "Error:method-argument-type"],
  );
});

test("a type named in a signature is still that type, wherever it was declared", () => {
  const { tokens } = answered();
  assert.equal(tokens.find((token) => token.text === "Duration")?.includedThrough, "modules/time/duration");
  assert.equal(tokens.find((token) => token.text === "Duration")?.declaredAt, undefined);
  assert.deepEqual(tokens.find((token) => token.text === "Timer")?.declaredAt, {
    line: 1,
    startChar: 3,
    length: 5,
  });
});

test("signature references do not create an extra binding at their position", () => {
  // Direct Type references are the binding identity. The signature walk marks their
  // occurrence but never invents a parameter place separate from the Type declaration.
  const tokens: SemanticToken[] = [];
  const emitter = emitterInto(tokens, 2, bindingsIn(DECLARATIONS, itemsOnLine(SOURCE)));
  signatureRoles(METHOD, [{ kind: "ident", text: "tp", startChar: 0 }], emitter);
  assert.deepEqual(tokens, [], "no direct Type reference stands on this malformed line");
});
