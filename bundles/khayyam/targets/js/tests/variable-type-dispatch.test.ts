/* For license and copyright information please see the LEGAL file in the code repository */

import assert from "node:assert/strict";
import test from "node:test";

import { emitUnit } from "../src/emit.ts";
import { compileProgram } from "../src/program.ts";

const BUDGET_SECONDS = 30;
const TIER = "unit";
const COST = { subprocesses: 0, writes_files: false, clock_waits: false };
const options = { timeout: BUDGET_SECONDS * 1000 };
const URI = "tests/variable-type-dispatch.kh";
const SOURCE = [
  "tp Value cp {}",
  "tp inner vr { Value }",
  "tp slot vr { inner }",
  "tp Host cp {",
  "    slot",
  "}",
  "",
  "tp DirectSlot mt (slot) () ()",
  "tp DirectInner mt (inner) () ()",
  "tp ParentValue mt (Value) () ()",
  "",
  "tp Read mt (Host) () () {",
  "    Host.slot.DirectSlot()()",
  "    Host.slot.DirectInner()()",
  "    Host.slot.ParentValue()()",
  "}",
  "",
].join("\n");

test("Variable Type method dispatch preserves the binding and unwraps one parent per inheritance step", options, async () => {
  const result = compileProgram({
    root: URI,
    files: { read: (path) => (path === URI ? SOURCE : undefined) },
    links: {},
    buildRoot: "build",
  });
  assert.equal(result.ok, true, result.ok ? "" : result.problem);
  if (!result.ok) return;

  const artifact = emitUnit(result.program, URI);
  assert.match(artifact, /slot\$DirectSlot\(Host\.slot\);/);
  assert.match(artifact, /inner\$DirectInner\(Host\.slot\.value\);/);
  assert.match(artifact, /Value\$ParentValue\(Host\.slot\.value\.value\);/);

  const loaded = (await import(
    `data:text/javascript,${encodeURIComponent(artifact)}`
  )) as Record<string, unknown>;
  const observed: unknown[] = [];
  (loaded["supply"] as (implementations: Record<string, unknown>) => void)({
    "slot$DirectSlot": (receiver: unknown) => observed.push(receiver),
    "inner$DirectInner": (receiver: unknown) => observed.push(receiver),
    "Value$ParentValue": (receiver: unknown) => observed.push(receiver),
  });
  const Host = loaded["Host"] as new (values: Record<string, unknown>) => { slot: { value: unknown } };
  const value = { identity: "parent-value" };
  const inner = { value };
  const slot = { value: inner };
  const host = new Host({ slot });
  (loaded["Host$Read"] as (receiver: unknown) => void)(host);

  assert.equal(observed[0], host.slot);
  assert.equal(observed[1], slot);
  assert.equal(observed[2], inner);
});

test("body-local Variable Types dispatch through their declared parent", options, () => {
  const source = [
    "tp Value cp {}",
    "tp inner vr { Value }",
    "tp Host cp {}",
    "tp DirectInner mt (inner) () ()",
    "tp ParentValue mt (Value) () ()",
    "tp Read mt (Host) () () {",
    "    tp local vr { inner }",
    "    local.DirectInner()()",
    "    local.ParentValue()()",
    "}",
    "",
  ].join("\n");
  const result = compileProgram({
    root: URI,
    files: { read: (path) => (path === URI ? source : undefined) },
    links: {},
    buildRoot: "build",
  });
  assert.equal(result.ok, true, result.ok ? "" : result.problem);
  if (!result.ok) return;

  const artifact = emitUnit(result.program, URI);
  assert.match(artifact, /inner\$DirectInner\(local\$\.value\);/);
  assert.match(artifact, /Value\$ParentValue\(local\$\.value\.value\);/);
});
