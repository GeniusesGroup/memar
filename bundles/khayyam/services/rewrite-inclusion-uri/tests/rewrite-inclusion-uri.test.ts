/* For license and copyright information please see the LEGAL file in the code repository */

import assert from "node:assert/strict";
import { mkdtempSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";

import {
  matchesInclusionUri,
  retargetInclusionUri,
  rewriteInclusionUri,
  type RewriteOptions,
} from "../rewrite-inclusion-uri.ts";

// Unit: Rewrite_Inclusion_URI — only tp-in quoted URIs in .kh units; segment-bounded
// old→new; dry-run lists; --write applies. Not declaration-rename; not Text Retarget.

export const BUDGET_SECONDS = 30;
export const SUBJECT = "Rewrite_Inclusion_URI: protocol/rewrite-inclusion-uri.kh";

test("matchesInclusionUri keeps segment boundaries (type vs types)", () => {
  assert.equal(matchesInclusionUri("modules/math/type", "modules/math/type"), true);
  assert.equal(matchesInclusionUri("modules/math/type/protocol/type.kh", "modules/math/type"), true);
  assert.equal(matchesInclusionUri("modules/math/types", "modules/math/type"), false);
  assert.equal(matchesInclusionUri("modules/math/types/protocol/types.kh", "modules/math/type"), false);
  assert.equal(matchesInclusionUri("modules/math/type-include", "modules/math/type"), false);
  assert.equal(matchesInclusionUri("modules/math", "modules/math/type"), false);
});

test("retargetInclusionUri rewrites exact and child paths only", () => {
  assert.equal(
    retargetInclusionUri("modules/math/type", "modules/math/type", "modules/math/kind"),
    "modules/math/kind",
  );
  assert.equal(
    retargetInclusionUri(
      "modules/math/type/protocol/type.kh",
      "modules/math/type",
      "modules/math/kind",
    ),
    "modules/math/kind/protocol/type.kh",
  );
  assert.equal(
    retargetInclusionUri("modules/math/types", "modules/math/type", "modules/math/kind"),
    null,
  );
});

function corpus(files: Record<string, string>): { root: string; options: RewriteOptions } {
  const root = mkdtempSync(join(tmpdir(), "khayyam-rewrite-uri-"));
  for (const [relative, text] of Object.entries(files)) {
    const absolute = join(root, relative);
    mkdirSync(join(absolute, ".."), { recursive: true });
    writeFileSync(absolute, text, "utf8");
  }
  return {
    root,
    options: {
      root,
      unit: ".kh",
      values: ["modules"],
      excludes: [],
      old: "modules/math/type",
      to: "modules/math/kind",
    },
  };
}

test("dry-run lists dependents and writes nothing", () => {
  const { root, options } = corpus({
    "modules/a.kh": 'tp Type in "modules/math/type/protocol/type.kh"\n',
    "modules/b.kh": 'tp Types in "modules/math/types/protocol/types.kh"\n',
    "modules/c.md": 'tp Type in "modules/math/type/protocol/type.kh"\n',
  });
  const summary = rewriteInclusionUri({ ...options, write: false });
  assert.equal(summary.dependents, 1);
  assert.equal(summary.rewrites, 1);
  assert.equal(summary.written, false);
  assert.deepEqual(
    summary.sites.map((site) => ({ path: site.path, from: site.from, to: site.to })),
    [
      {
        path: "modules/a.kh",
        from: "modules/math/type/protocol/type.kh",
        to: "modules/math/kind/protocol/type.kh",
      },
    ],
  );
  assert.equal(
    readFileSync(join(root, "modules/a.kh"), "utf8"),
    'tp Type in "modules/math/type/protocol/type.kh"\n',
  );
  assert.equal(
    readFileSync(join(root, "modules/b.kh"), "utf8"),
    'tp Types in "modules/math/types/protocol/types.kh"\n',
  );
});

test("write rewrites only matching .kh inclusion URIs", () => {
  const { root, options } = corpus({
    "modules/a.kh":
      'tp Type in "modules/math/type/protocol/type.kh"\ntp Types in "modules/math/types/protocol/types.kh"\n',
    "modules/note.md": 'see modules/math/type\n',
  });
  const summary = rewriteInclusionUri({ ...options, write: true });
  assert.equal(summary.written, true);
  assert.equal(summary.dependents, 1);
  assert.equal(summary.rewrites, 1);
  assert.equal(
    readFileSync(join(root, "modules/a.kh"), "utf8"),
    'tp Type in "modules/math/kind/protocol/type.kh"\ntp Types in "modules/math/types/protocol/types.kh"\n',
  );
  assert.equal(readFileSync(join(root, "modules/note.md"), "utf8"), "see modules/math/type\n");
});

test("exact URI match without trailing child is rewritten", () => {
  const { root, options } = corpus({
    "modules/a.kh": 'tp Type in "modules/math/type"\n',
  });
  const summary = rewriteInclusionUri({ ...options, write: true });
  assert.equal(summary.rewrites, 1);
  assert.equal(
    readFileSync(join(root, "modules/a.kh"), "utf8"),
    'tp Type in "modules/math/kind"\n',
  );
});

test("refuses empty old or identical old and new", () => {
  const { options } = corpus({ "modules/a.kh": 'tp Type in "modules/math/type"\n' });
  assert.throws(() => rewriteInclusionUri({ ...options, old: "" }), /refused/i);
  assert.throws(
    () => rewriteInclusionUri({ ...options, old: "modules/math/type", to: "modules/math/type" }),
    /refused/i,
  );
});
