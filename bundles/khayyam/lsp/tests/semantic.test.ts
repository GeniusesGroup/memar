/* For license and copyright information please see the LEGAL file in the code repository */

import assert from "node:assert/strict";
import test from "node:test";

import { ROLES, scopeFor } from "../src/contract.ts";
import { semanticRoles } from "../src/semantic.ts";

// What the roles of a document say about the names standing in it: one role per identity,
// the same at every position that identity stands in. The load-bearing claim is the first
// test here — a role names what a name IS, never where it appears — so this file is the
// suite that holds a role from drifting into a position.
//
// What a line's own shape makes a name is in [block-roles.test.ts](./block-roles.test.ts),
// what a signature says is in [signature.test.ts](./signature.test.ts), and what a reader
// is still given for a document the frontend could not read is in
// [recovery.test.ts](./recovery.test.ts).

const SOURCE = [
  'tp Bool in "memar/math/boolean"',
  'tp Reader ab',
  'tp String cp {}',
  'tp key vr { String }',
  'tp Error cp {}',
  'tp err vr { Error }',
  'tp U8 cp {}',
  'tp data vr { U8 }',
  "tp Buffer cp { data }",
  "tp Set mt (Reader) (key) (err) {",
  "\ttp local vr { Buffer }",
  "\tkey.CopyFrom(local)(err)",
  "\tBool.IsTrue()",
  "}",
  "",
].join("\n");

function roleOf(text: string, occurrence = 0): string {
  const found = semanticRoles(SOURCE).filter((token) => token.text === text);
  const token = found[occurrence];
  assert.ok(token, `'${text}' #${occurrence} not found in the analysed source`);
  return token.role;
}

test("every role the resolver emits is a role the display contract defines", () => {
  for (const token of semanticRoles(SOURCE)) {
    assert.ok(ROLES.includes(token.role), `${token.role} is not in the contract`);
  }
});

test("a type brought in by an inclusion keeps the inclusion role everywhere it is used", () => {
  assert.equal(roleOf("Bool", 0), "included-type"); // the inclusion line
  assert.equal(roleOf("Bool", 1), "included-type"); // the use in a method body
});

test("an inclusion and a local abstraction do not share a role", () => {
  assert.equal(roleOf("Bool", 0), "included-type");
  assert.equal(roleOf("Reader", 0), "abstraction"); // the declaration
});

test("a direct Variable Type signature identifies the slot and its body binding", () => {
  assert.equal(roleOf("key", 0), "variable-type"); // the slot's Variable Type declaration
  assert.equal(roleOf("key", 1), "variable-type"); // the direct Type reference
  assert.equal(roleOf("key", 2), "variable-type"); // the body refers to the same Type identity
});

test("a slot Variable Type and an included Type keep their own roles", () => {
  assert.notEqual(roleOf("key", 1), roleOf("Bool", 0));
});

test("a body Variable Type keeps its role when used", () => {
  // The owner's split of 2026-09-28: a `vr` in a body and a `vr` at file level are
  // two identities with two different scopes of validity, so they are two roles
  // (display.json -> variable-type). This assertion was `variable` until the split;
  // the shape it fixes is the name the body declaration now carries.
  assert.equal(roleOf("local", 0), "variable-type");
  assert.equal(roleOf("local", 0), roleOf("key", 2));
});

test("a name declared in a method body carries its role at its declaration and at its use", () => {
  // A role names what an identifier IS, never where it appears, so the split is not
  // a declaration-site role with a fallback at the use site: the use in the body
  // resolves to the declaration and answers the same role (display.json -> principles).
  assert.equal(roleOf("local", 1), "variable-type");
});

test("signature Type identities and body Variable Types keep their declared roles", () => {
  // A signature refers to an existing Type identity; it does not introduce a second
  // parameter identity. Each name therefore carries its declaration's role everywhere.
  const source = [
    "tp Buffer cp {}",
    "tp held vr { Buffer }",
    "tp p vr { Buffer }",
    "tp Run mt (Buffer) (p) () {",
    "\ttp scratch vr { Buffer }",
    "\tscratch.Copy(p)(held)",
    "}",
    "",
  ].join("\n");
  const rolesOf = (text: string) =>
    semanticRoles(source)
      .filter((token) => token.text === text)
      .map((token) => token.role);
  assert.deepEqual(rolesOf("p"), ["variable-type", "variable-type", "variable-type"]);
  assert.deepEqual(rolesOf("scratch"), ["variable-type", "variable-type"]);
  assert.deepEqual(rolesOf("held"), ["variable-type", "variable-type"]);
  assert.equal(new Set([...rolesOf("p"), ...rolesOf("scratch"), ...rolesOf("held")]).size, 1);
});

test("a name declared at file level keeps the file-level role inside a body", () => {
  // The other half of the split, and the reason the file-level role was not renamed:
  // a `vr` at file level is the same identity wherever it is used, body included.
  const source = [
    "tp Buffer cp {}",
    "tp held vr { Buffer }",
    "tp Run mt (Buffer) () () {",
    "\ttp scratch vr { Buffer }",
    "\tCopy(held)(scratch)",
    "}",
    "",
  ].join("\n");
  const rolesOf = (text: string) =>
    semanticRoles(source)
      .filter((token) => token.text === text)
      .map((token) => token.role);
  assert.deepEqual(rolesOf("held"), ["variable-type", "variable-type"]);
  assert.deepEqual(rolesOf("scratch"), ["variable-type", "variable-type"]);
});

test("a body declaration that shadows a file-level name is the body's own", () => {
  // The body is the narrower scope, so a name declared in it is that declaration for
  // the length of the body even where the file declares the same name. A name collision
  // is an architecture error rather than a disambiguation problem, and the reader is told
  // which of the two it is looking at.
  const source = [
    "tp Buffer cp {}",
    "tp same vr { Buffer }",
    "tp Run mt (Buffer) () () {",
    "\ttp same vr { Buffer }",
    "\tCopy(same)()",
    "}",
    "",
  ].join("\n");
  const inside = semanticRoles(source).filter((token) => token.line === 4);
  assert.deepEqual(
    inside.map((token) => `${token.text}:${token.role}`),
    ["Copy:method", "same:variable-type"],
  );
  assert.equal(semanticRoles(source).find((token) => token.text === "same" && token.line === 1)?.role, "variable-type");
});

test("a type declared in this file keeps its own role when used", () => {
  assert.equal(roleOf("Buffer", 0), "capsule");
  assert.equal(roleOf("Buffer", 1), "capsule");
});

test("a method keeps the method role at its declaration and at a call site", () => {
  assert.equal(roleOf("CopyFrom"), "method");
  assert.equal(scopeFor("method"), "entity.name.function.khayyam");
});

test("keywords and subtypes are told apart", () => {
  assert.equal(roleOf("tp", 0), "keyword");
  assert.equal(roleOf("in", 0), "subtype");
});

test("an inclusion path is a file uri", () => {
  const tokens = semanticRoles(SOURCE);
  const uri = tokens.find((token) => token.role === "file-uri");
  assert.ok(uri);
  assert.match(uri!.text, /^".*"$/);
});

test("a Capsule member names its separately declared Variable Type", () => {
  assert.equal(roleOf("data"), "variable-type");
});

test("no two tokens cover the same place in the document", () => {
  for (const source of [SOURCE, "tp other vr { Nothing }\n", "tp A cp {\n  x y\n}\n"]) {
    const tokens = semanticRoles(source);
    for (let at = 1; at < tokens.length; at += 1) {
      const previous = tokens[at - 1]!;
      const token = tokens[at]!;
      const overlaps =
        token.line === previous.line && token.startChar < previous.startChar + previous.length;
      assert.ok(!overlaps, `${token.text} at L${token.line}:${token.startChar} overlaps ${previous.text}`);
    }
  }
});

test("an unbound name is an identifier reference, never a declaration", () => {
  const tokens = semanticRoles("tp other vr { Nothing }\n");
  const roles = tokens.map((token) => `${token.text}:${token.role}`);
  assert.deepEqual(roles, ["tp:keyword", "other:variable-type", "vr:subtype", "Nothing:type-reference"]);
});

test("a quoted form that is no inclusion's path is not a path", () => {
  // The contract gives a quoted literal the `string` role and names the role
  // reserved; `file-uri` is the path an `in` inclusion routes to, so a literal in a
  // body is not one.
  const source = ["tp Host ab", "tp Run mt (Host) () () {", '\td.Copy("2")', "}", ""].join("\n");
  const literal = semanticRoles(source).find((token) => token.role === "string");
  assert.ok(literal);
  assert.equal(literal!.text, '"2"');
  assert.equal(semanticRoles(source).filter((token) => token.role === "file-uri").length, 0);
});
