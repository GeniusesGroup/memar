/* For license and copyright information please see the LEGAL file in the code repository */

import assert from "node:assert/strict";
import test from "node:test";
import { Upgrade_Signatures, upgradeSignatures } from "../upgrade-signatures.ts";

const imported = 'tp Time_Point in "modules/time/time_point/protocol/time-point.kh"';
const primitive = 'tp time_point in "modules/time/time_point/primitive/time-point.kh"';

test("the service uses the same transformation for local and incoming calls", () => {
  const request = { GetSource: () => imported + '\ntp When mt (Timer) () (t Time_Point)\n' };
  const service = new Upgrade_Signatures();
  const [local, localError] = service.Invoke(request);
  const [incoming, incomingError] = service.HandleIncoming(null, request);
  assert.equal(localError, null);
  assert.equal(incomingError, null);
  assert.equal(local?.GetSource(), incoming?.GetSource());
  assert.ok(local?.GetSource().includes(primitive));
});

test("upgrades named time inputs and results with the domain primitive", () => {
  const source = imported + '\r\ntp Set mt (Timer) (t Time_Point) (err)\r\ntp When mt (Timer) () (t Time_Point)\r\n';
  const result = upgradeSignatures(source);
  assert.equal(result.refused, undefined);
  assert.equal(result.rewrites, 2);
  assert.ok(result.source.includes(primitive));
  assert.ok(result.source.includes('(time_point) (err)'));
  assert.ok(result.source.includes('() (time_point)'));
  assert.ok(result.source.includes('\r\n'));
  assert.equal(upgradeSignatures(result.source).rewrites, 0);
});

test("upgrades duration inputs and outputs without replacing the abstraction", () => {
  const duration = 'tp Duration in "modules/time/duration/protocol/duration.kh"';
  const source = duration + '\ntp Start mt (Timer) (d Duration) (err)\n' +
    'tp Tick mt (Ticker) (first Duration, interval Duration) (remaining Duration)\n';
  const result = upgradeSignatures(source);
  assert.equal(result.rewrites, 1);
  assert.ok(result.source.includes('tp duration in "modules/time/duration/primitive/duration.kh"'));
  assert.ok(result.source.includes('(first Duration, interval Duration) (remaining Duration)'));
  assert.equal(upgradeSignatures(result.source).rewrites, 0);
});

test("preserves distinct roles when a primitive name would collide", () => {
  const duration = 'tp Duration in "modules/time/duration/protocol/duration.kh"';
  const source = duration + '\ntp Tick mt (Ticker) (duration, d Duration) ()\n';
  assert.equal(upgradeSignatures(source).source, source);
});

test("preserves names shared across input and output groups", () => {
  const source = imported + '\n' + 'tp F mt (X) (time_point Other) (t Time_Point)\n';
  assert.equal(upgradeSignatures(source).source, source);
  const repeated = imported + '\n' + 'tp F mt (X) (start Time_Point) (end Time_Point)\n';
  assert.equal(upgradeSignatures(repeated).source, repeated);
});

test("keeps an import used outside the changed signatures", () => {
  const source = imported + '\ntp Holder cp { Time_Point }\ntp When mt (Timer) () (t Time_Point)\n';
  const result = upgradeSignatures(source);
  assert.ok(result.source.includes(imported));
  assert.ok(result.source.includes(primitive));
});

test("preserves comments, strings and methods whose bodies use the name", () => {
  const source = imported + '\n// tp Fake mt (X) () (t Time_Point)\n' +
    'tp When mt (Timer) () (t Time_Point) { Use(t)() }\n' +
    'tp Text mt (X) () () { Print("t Time_Point")() }\n';
  const result = upgradeSignatures(source);
  assert.equal(result.source, source);
  assert.equal(result.rewrites, 0);
});

test("refuses a conflicting primitive declaration", () => {
  const source = imported + '\ntp time_point vr { Other }\ntp When mt (Timer) () (t Time_Point)\n';
  const result = upgradeSignatures(source);
  assert.ok(result.refused);
  assert.equal(result.source, source);
});

test("supports explicitly mapped types without guessing other names", () => {
  const source = 'tp Duration in "example/duration.kh"\ntp Wait mt (Timer) (d Duration) (x Other)\n';
  const result = upgradeSignatures(source, [{
    type: "Duration", primitive: "duration", typePath: "example/duration.kh", primitivePath: "example/primitive/duration.kh"
  }]);
  assert.equal(result.rewrites, 1);
  assert.ok(result.source.includes('(duration) (x Other)'));
});
