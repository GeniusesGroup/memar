/* For license and copyright information please see the LEGAL file in the code repository */
import assert from "node:assert/strict";
import test from "node:test";
import { compileProgram, emitUnit } from "../src/program.ts";
export const BUDGET_SECONDS = 10;
export const SUBJECT = "JavaScript target call on an abstraction receiver";

test.todo("a call reaches the implementation of each conforming receiver", async () => {
  const source = ['tp Reader ab', 'tp Read mt (self Reader) () ()', 'tp First cp {}', 'tp Read mt (self First) () ()', 'tp Second cp {}', 'tp Read mt (self Second) () ()', 'tp Caller cp {}', 'tp Run mt (self Caller) (reader Reader) () {', '  reader.Read()()', '}', ''].join('\n');
  const compiled = compileProgram({ root: "dispatch.kh", files: { read: path => path === "dispatch.kh" ? source : undefined }, links: {}, buildRoot: "build" });
  assert.equal(compiled.ok, true, compiled.ok ? "" : compiled.problem);
  if (!compiled.ok) return;
  const artifact = emitUnit(compiled.program, "dispatch.kh");
  const module = await import(`data:text/javascript,${encodeURIComponent(artifact)}`);
  const reached: string[] = [];
  module.supply({ "First$Read": () => reached.push("first"), "Second$Read": () => reached.push("second") });
  module.Caller$Run(new module.Caller(), { value: new module.First() });
  module.Caller$Run(new module.Caller(), { value: new module.Second() });
  assert.deepEqual(reached, ["first", "second"]);
});
