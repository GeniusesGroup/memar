/* For license and copyright information please see the LEGAL file in the code repository */

import assert from "node:assert/strict";
import test from "node:test";

import { holding, PROBE, Server } from "./harness.ts";
import type { Location } from "./wire.ts";
import { characterOn, linesOf } from "./definition-fixture.ts";

// What a definition is on the wire: a document and a range, or nothing. These drive the
// real server over its own stdio, because a statement about the wire is only checkable on
// the wire — a unit test of a helper passes whatever shape the helper was handed.
//
// Every document here is one this file wrote. `main.kh` was the owner's local scratch
// file for the language and the extension, and the sources are an unreviewed
// archive: a shape pinned to either is a shape that changes when someone curates either.

const SOURCE = [
  "tp Buffer cp {}",
  "tp held vr { Buffer }",
  "tp n vr { U8 }",
  "tp Run mt (Buffer) (n) () {",
  "\ttp scratch vr { Buffer }",
  "\tscratch.Copy(n)(held)",
  "}",
  "",
].join("\n");

const LINES = linesOf(SOURCE);
/** What the server answers on the wire for the name standing on a line, which is the
 *  question these tests are about — not what the toolchain's own function answers for
 *  the same position, which the unit tests in this set already cover. */
const ask = (server: Server, line: number, name: string) =>
  server.request<Location | null>("textDocument/definition", {
    textDocument: { uri: PROBE },
    position: { line, character: characterOn(LINES, line, name) },
  });

test("the server declares that it answers definitions", async (t) => {
  const server = new Server();
  t.after(() => server.stop());
  const initialized = await server.request<{ capabilities: { definitionProvider: boolean } }>(
    "initialize",
    { processId: process.pid, rootUri: null, capabilities: {} },
  );
  // A capability the client reads before it asks for anything: a provider the server
  // does not declare is one the editor never sends the request to, so the answer below
  // would be a claim about a request no reader makes.
  assert.equal(initialized.capabilities.definitionProvider, true);
});

test("a name in a body reaches its Variable Type declaration, over the wire", async (t) => {
  const server = await holding(SOURCE);
  t.after(() => server.stop());
  const signature = 3;
  const use = 5;
  assert.deepEqual(await ask(server, use, "scratch"), {
    uri: PROBE,
    range: {
      start: { line: 4, character: characterOn(LINES, 4, "scratch") },
      end: { line: 4, character: characterOn(LINES, 4, "scratch") + 7 },
    },
  });
  assert.deepEqual(await ask(server, use, "n"), {
    uri: PROBE,
    range: {
      start: { line: 2, character: characterOn(LINES, 2, "n") },
      end: { line: 2, character: characterOn(LINES, 2, "n") + 1 },
    },
  });
  // The same answer at the declaration itself: one binding answers at every position it
  // stands in, and a definition that answered the use only would say otherwise.
  assert.deepEqual(await ask(server, 4, "scratch"), await ask(server, use, "scratch"));
  assert.deepEqual(await ask(server, 5, "held"), {
    uri: PROBE,
    range: {
      start: { line: 1, character: characterOn(LINES, 1, "held") },
      end: { line: 1, character: characterOn(LINES, 1, "held") + 4 },
    },
  });
});

test("a position standing on no name answers nothing, and that is an answer", async (t) => {
  const server = await holding(SOURCE);
  t.after(() => server.stop());
  for (const [line, character] of [[0, 0], [5, 0], [7, 0]] as const) {
    assert.equal(
      await server.request<Location | null>("textDocument/definition", {
        textDocument: { uri: PROBE },
        position: { line, character },
      }),
      null,
      `${line}:${character}`,
    );
  }
});

test("a definition stays with its Type identity when the direct signature changes", async (t) => {
  // A signature reference does not declare a new parameter name. Adding another Type
  // to the group leaves the definition of n at the Variable Type declaration.
  const after = SOURCE.replace("(n)", "(held, n)");
  const server = await holding(SOURCE);
  t.after(() => server.stop());
  const before = await ask(server, 5, "n");
  assert.equal(before?.range.start.line, 2);

  server.notify("textDocument/didChange", {
    textDocument: { uri: PROBE, version: 2 },
    contentChanges: [{ text: after }],
  });
  await server.publishedFor(PROBE);
  const moved = await ask(server, 5, "n");
  assert.deepEqual(moved, before, "the same Type identity still owns this name after the signature edit");
});

test("a document this server holds no text for is refused by name, the way roles are", async (t) => {
  const server = await holding(SOURCE);
  t.after(() => server.stop());
  await assert.rejects(
    () =>
      server.request("textDocument/definition", {
        textDocument: { uri: "file:///c:/scratch/never-opened.kh" },
        position: { line: 0, character: 0 },
      }),
    /textDocument\/didOpen never arrived/,
    "an empty answer for a document the server never read would be a fault read as a success",
  );
});
