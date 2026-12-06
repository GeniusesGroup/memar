/* For license and copyright information please see the LEGAL file in the code repository */

import assert from "node:assert/strict";
import test from "node:test";

import { semanticRoles } from "../src/semantic.ts";

export const BUDGET_SECONDS = 10;

// What the block a line stands in makes of the names on it: a capsule's field line
// declares where a body statement only uses, and a scope declared inside a method body
// carries its role and its statements. The block is a fact about the document and not
// about a line — which line opens the body is not on the line that stands in it — so this
// is the subject the role-per-identity suite cannot answer on its own.

test("a scope declared inside a method body carries the scope role", () => {
  const source = [
    "tp Host ab",
    "tp Run mt (Host) () () {",
    "    tp Step sc {",
    "    }",
    "    tp local vr { Host }",
    "}",
    "",
  ].join("\n");
  const roles = semanticRoles(source).map((token) => `${token.text}:${token.role}`);
  assert.deepEqual(roles, [
    "tp:keyword",
    "Host:abstraction",
    "ab:subtype",
    "tp:keyword",
    "Run:method",
    "mt:subtype",
    // The owner type is Host, which this file declared as an abstraction, so it is
    // an abstraction here too: one identity, one role (the contract's first
    // principle). `method-owner-type` is the answer for an owner type this file
    // does not state.
    "Host:abstraction",
    "tp:keyword",
    "Step:scope",
    "sc:subtype",
    // The scope's own closing brace ends the scope, so what follows it is still
    // read as a method body: a variable declared there is a variable of the body.
    "tp:keyword",
    "local:variable-type",
    "vr:subtype",
    "Host:abstraction",
  ]);
});

test("a unit-level scope and its local declarations have scope roles without method capture", () => {
  const source = [
    "tp Host ab",
    "tp item vr { Host }",
    "tp Run mt (Host) (item) ()",
    "tp Work sc {",
    "    tp Local vr { Host }",
    "    item.Copy()",
    "}",
    "",
  ].join("\n");
  const roles = semanticRoles(source).map((token) => `${token.text}:${token.role}`);
  assert.deepEqual(roles, [
    "tp:keyword", "Host:abstraction", "ab:subtype",
    "tp:keyword", "item:variable-type", "vr:subtype", "Host:abstraction",
    "tp:keyword", "Run:method", "mt:subtype", "Host:abstraction", "item:variable-type",
    "tp:keyword", "Work:scope", "sc:subtype",
    "tp:keyword", "Local:variable-type", "vr:subtype", "Host:abstraction",
    "item:variable-type", "Copy:method",
  ]);
});

test("a block closed on its declaration's own line holds nothing after it", () => {  // `tp X cp {}` is a capsule with no fields, and `tp Y mt (...) (...) (...) {}`
  // is a method with an empty body; the sources write both. A block that opens and
  // closes on one line must not be treated as still open, or every line after it is
  // read inside a block that already ended.
  const source = [
    "tp Counter cp {}",
    "tp Integer cp {}",
    "tp limit vr { Integer }",
    "tp other vr { Integer }",
    "tp sum vr { Integer }",
    "tp n vr { Integer }",
    "tp Run mt (Counter) (limit) () {",
    "\tlimit.Copy()",
    "}",
    "tp Add mt (Counter) (other) (sum) {}",
    "tp Use mt (Counter) (n) () {",
    "\tAdd(n)",
    "}",
    "",
  ].join("\n");
  const roleOfText = (text: string) => semanticRoles(source).filter((token) => token.text === text);
  const limit = roleOfText("limit");
  assert.equal(limit.length, 3);
  assert.deepEqual(limit.map((token) => token.role), ["variable-type", "variable-type", "variable-type"]);
  const n = roleOfText("n");
  assert.deepEqual(n.map((token) => token.role), ["variable-type", "variable-type", "variable-type"]);
  const other = roleOfText("other");
  assert.deepEqual(other.map((token) => token.role), ["variable-type", "variable-type"]);
});

test("a Variable Type keeps its identity role inside a scope's body", () => {
  // A scope is declared inside a method body and its statements are written there,
  // so a Type used in the signature is the same Type inside the scope.
  const source = [
    "tp Host ab",
    "tp d vr { Host }",
    "tp Run mt (Host) (d) () {",
    "    tp Step sc {",
    "        d.Copy()",
    "    }",
    "}",
    "",
  ].join("\n");
  const rolesOf = (text: string) =>
    semanticRoles(source)
      .filter((token) => token.text === text)
      .map((token) => token.role);
  assert.deepEqual(rolesOf("d"), ["variable-type", "variable-type", "variable-type"]);
  assert.deepEqual(rolesOf("Copy"), ["method"]);
});
