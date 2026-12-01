/* For license and copyright information please see the LEGAL file in the code repository */
import assert from "node:assert/strict";
import test from "node:test";
import { readCommands } from "../src/body.ts";
export const BUDGET_SECONDS = 10;
export const SUBJECT = "Khayyam method invocation quoted form";

test("quoted forms in the influencing group remain distinct from names", () => {
  assert.deepEqual(readCommands('Writer.Write("سلام", input, "") (out)\n'), {
    ok: true, commands: [{ form: "invoke", receiver: "Writer", method: "Write", influencing: [{ form: "quoted", text: "سلام" }, "input", { form: "quoted", text: "" }], influenced: ["out"] }],
  });
});

test("quoted forms are refused in output and receiver positions", () => {
  for (const source of ['Writer.Write()("out")\n', '"Writer".Write()()\n', '"value"\n']) assert.equal(readCommands(source).ok, false, source);
});
