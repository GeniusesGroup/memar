/* For license and copyright information please see the LEGAL file in the code repository */

import assert from "node:assert/strict";
import { mkdtempSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";

import { upgradeErrorResults, upgradeCorpus } from "../upgrade-error-results.ts";

export const BUDGET_SECONDS = 30;
export const SUBJECT = "Upgrade_Error_Results: protocol/upgrade-error-results.kh";

const errorImport = 'tp Error in "modules/process/error/protocol/error.kh"';
const errImport = 'tp err in "modules/process/error/primitive/err.kh"';

test("replaces only method result parameters and imports the canonical primitive", () => {
  const source = errorImport + '\n' +
    'tp Read mt (Reader) (e Error) (value String, e Error)\n' +
    '// tp Fake mt (X) () (e Error)\n' +
    '/* tp Fake mt (X) () (e Error) */\n' +
    'tp Text mt (X) () (str) {\n  Print("e Error")\n}\n';
  const result = upgradeErrorResults(source);
  assert.equal(result.refused, undefined);
  assert.equal(result.rewrites, 1);
  assert.ok(result.source.includes(errImport));
  assert.ok(result.source.includes('(e Error) (value String, err)'));
  assert.ok(result.source.includes('// tp Fake mt (X) () (e Error)'));
  assert.ok(result.source.includes('Print("e Error")'));
  assert.ok(result.source.includes(errorImport));
  assert.equal(upgradeErrorResults(result.source).rewrites, 0);
});

test("also upgrades legacy err and error result names", () => {
  const result = upgradeErrorResults(errorImport + '\n' +
    'tp Read mt (Reader) () (err Error)\n' +
    'tp Write mt (Writer) () (value String, error Error)\n');
  assert.equal(result.rewrites, 2);
  assert.ok(result.source.includes('() (err)'));
  assert.ok(result.source.includes('(value String, err)'));
  assert.ok(result.source.includes(errImport));
});

test("replaces an unused Error import and preserves CRLF", () => {
  const result = upgradeErrorResults(errorImport + '\r\ntp Read mt (Reader) () (e Error)\r\n');
  assert.equal(result.source, errImport + '\r\ntp Read mt (Reader) () (err)\r\n');
});

test("reuses the canonical import and refuses a conflicting err declaration", () => {
  const source = errorImport + '\n' + errImport + '\ntp Read mt (Reader) () (e Error)\n';
  const result = upgradeErrorResults(source);
  assert.equal(result.rewrites, 1);
  assert.equal(result.source.split(errImport).length, 2);
  const conflict = 'tp err vr { String }\n' + source;
  const refused = upgradeErrorResults(conflict);
  assert.ok(refused.refused);
  assert.equal(refused.source, conflict);
});

test("refuses ambiguous results and missing imports without modifying the source", () => {
  for (const source of [
    errorImport + '\ntp Read mt (Reader) () (e Error, e Error)\n',
    'tp Read mt (Reader) () (e Error)\n',
    errorImport + '\ntp Read mt (Reader) () (err String, e Error)\n',
  ]) {
    const result = upgradeErrorResults(source);
    assert.ok(result.refused);
    assert.equal(result.source, source);
  }
});

test("corpus defaults to dry run and applies only selected Khayyam units", () => {
  const root = mkdtempSync(join(tmpdir(), "khayyam-error-upgrade-"));
  mkdirSync(join(root, "modules"), { recursive: true });
  const source = errorImport + '\ntp Read mt (Reader) () (e Error)\n';
  writeFileSync(join(root, "modules", "a.kh"), source);
  writeFileSync(join(root, "modules", "a.md"), source);
  assert.equal(upgradeCorpus(root).filesChanged, 1);
  assert.equal(readFileSync(join(root, "modules", "a.kh"), "utf8"), source);
  assert.equal(upgradeCorpus(root, true).filesChanged, 1);
  assert.equal(readFileSync(join(root, "modules", "a.md"), "utf8"), source);
  assert.equal(upgradeCorpus(root).filesChanged, 0);
});
