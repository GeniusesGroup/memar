/* For license and copyright information please see the LEGAL file in the code repository */

import assert from "node:assert/strict";
import test from "node:test";

import { definitionAt } from "../src/definition.ts";
import { asking, characterOn, linesOf, SOURCE, URI } from "./definition-fixture.ts";

// A name nothing declares, and what "nothing" is when the document cannot be read. A
// definition that answers is a place a reader is sent, so every case here is a case where
// a sent place would be wrong: a reserved word, punctuation, a name no binding answers, a
// file the reader could not read in full, and a name the display contract does not
// recognise as an identity at all.

test("a name nothing declares has no definition", () => {
  const source = ["tp Holder cp {}", "tp Run mt (Holder) () () {", "\tMissing()", "}", ""].join("\n");
  const lines = linesOf(source);
  const nowhere: Array<[number, number, string]> = [
    [1, 0, "tp"], // reserved word
    [2, characterOn(lines, 2, ")"), ")"], // punctuation
    [2, characterOn(lines, 2, "Missing"), "Missing"], // no Type or Method in this file declares it
  ];
  for (const [line, character, what] of nowhere) {
    assert.equal(definitionAt(URI, source, { line, character }, asking), null, `${what} at ${line}:${character}`);
  }
});

test("a position standing on nothing answers nothing rather than the nearest name", () => {
  for (const [line, character] of [[0, 0], [5, 2], [5, 9], [10, 0], [12, 0]] as const) {
    assert.equal(definitionAt(URI, SOURCE, { line, character }, asking), null, `${line}:${character}`);
  }
});

test("a direct Type in an owner group resolves to that Type declaration", () => {
  const source = ["tp Buffer cp {}", "tp Run mt (Buffer) () () {", "}", ""].join("\n");
  const lines = linesOf(source);
  assert.deepEqual(
    definitionAt(URI, source, { line: 1, character: characterOn(lines, 1, "Buffer") }, asking),
    { uri: URI, line: 0, startChar: characterOn(lines, 0, "Buffer"), length: 6, name: "Buffer" },
    "the signature reference and declaration name one Type identity",
  );
});

test("a name in a document the reader could not read in full reaches what was read", () => {
  // The recovery is per declaration, so a line the frontend could not read costs the
  // file that line and nothing else — a definition is part of what a reader is owed
  // for the rest of the file, and it is lost by exactly the same fault as a role.
  const source = [
    "tp Reader ab",
    "tp Run mt (Reader) () () {",
    "    goto end",
    "    Copy(reader)",
    "}",
    "tp Later ab",
    "",
  ].join("\n");
  const lines = linesOf(source);
  assert.equal(
    definitionAt(URI, source, { line: 3, character: characterOn(lines, 3, "reader") }, asking),
    null,
    "the name after the fault is not bound, so it has no definition",
  );
  assert.deepEqual(
    definitionAt(URI, source, { line: 5, character: characterOn(lines, 5, "Later") }, asking),
    { uri: URI, line: 5, startChar: characterOn(lines, 5, "Later"), length: 5, name: "Later" },
    "the declaration after the fault still answers",
  );
});

test("a document that cannot be read at all answers nothing rather than throwing", () => {
  for (const source of ["tp\n", "tp X\n", "}\n", "tp X cp {\n", "vr\n", "/* unterminated"]) {
    assert.doesNotThrow(() => definitionAt(URI, source, { line: 0, character: 0 }, asking), source);
  }
});
