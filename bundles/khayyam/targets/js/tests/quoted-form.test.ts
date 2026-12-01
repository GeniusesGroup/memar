/* For license and copyright information please see the LEGAL file in the code repository */
import assert from "node:assert/strict";
import test from "node:test";
import { compileProgram } from "../src/program.ts";
export const BUDGET_SECONDS = 10;
export const SUBJECT = "JavaScript target quoted form refusal";

test("the target refuses rather than treating a quoted form as a name", () => {
  const source = ['tp Text cp {', '}', 'tp Writer cp {', '}', 'tp Write mt (self Writer) (input Text) ()', 'tp Run mt (self Writer) () () {', '  self.Write("hello")()', '}', ''].join('\n');
  const result = compileProgram({root: "demo.kh", files: {read: path => path === "demo.kh" ? source : undefined}, links: {}, buildRoot: "build"});
  assert.equal(result.ok, false);
  if (!result.ok) assert.match(result.problem, /cannot yet lower a quoted form to a CharacterRun/);
});

test("a call on an abstraction remains refused before quoted text can be lowered", () => {
  const source = ['tp Text ab', 'tp Producer ab', 'tp From mt (self Producer) (input Text) ()', 'tp Writer cp {', '}', 'tp Run mt (self Writer) () () {', '  Producer.From("hello")()', '}', ''].join('\n');
  const result = compileProgram({root: "demo.kh", files: {read: path => path === "demo.kh" ? source : undefined}, links: {}, buildRoot: "build"});
  assert.equal(result.ok, false);
  if (!result.ok) assert.match(result.problem, /contract of an abstraction/);
});

test.todo("a quoted form reaches a method on an abstraction as a CharacterRun", () => {
  const source = ['tp Text ab', 'tp Producer ab', 'tp From mt (self Producer) (input Text) ()', 'tp Writer cp {', '}', 'tp Run mt (self Writer) () () {', '  Producer.From("hello")()', '}', ''].join('\n');
  const result = compileProgram({root: "demo.kh", files: {read: path => path === "demo.kh" ? source : undefined}, links: {}, buildRoot: "build"});
  assert.equal(result.ok, true, result.ok ? "" : result.problem);
});
