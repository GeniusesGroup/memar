/* For license and copyright information please see the LEGAL file in the code repository */

import assert from "node:assert/strict";
import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { spawn } from "node:child_process";
import { spawnSync } from "node:child_process";
import { createInterface } from "node:readline";
import { fileURLToPath } from "node:url";
import test from "node:test";

export const TIER = "system";
export const BUDGET_SECONDS = 30;
export const COST = { subprocesses: 3, writes: true, waits: false };

test("generated memar_khayyam_inspect MCP tool answers exact overlay snapshots", async t => {
  const entry = fileURLToPath(new URL("../../cli/memar", import.meta.url));
  const state = mkdtempSync(join(tmpdir(), "memar-khayyam-inspect-"));
  const env = { ...process.env, MEMAR_SERVER_STATE: state, MEMAR_SERVER_IDLE: "-1", MEMAR_NO_AUTO_UPDATE: "1" };
  const child = spawn(process.env.PYTHON ?? "C:/Users/omid/.local/bin/python3.11.exe", [entry, "mcp_worker"], {
    env, stdio: ["pipe", "pipe", "pipe"],
  });
  t.after(async () => {
    child.stdin.end();
    await new Promise<void>(resolve => child.once("exit", () => resolve()));
    spawnSync(process.env.PYTHON ?? "C:/Users/omid/.local/bin/python3.11.exe", [entry, "resident_stop"], { encoding: "utf8", timeout: 15000, env });
    rmSync(state, { recursive: true, force: true });
  });
  const pending = new Map<number, (message: any) => void>();
  let errors = "";
  child.stderr.on("data", chunk => { errors += chunk.toString(); });
  child.on("exit", code => { for (const resolve of pending.values()) resolve({ error: { code, message: errors } }); });
  const lines = createInterface({ input: child.stdout });
  lines.on("line", line => { const message = JSON.parse(line); pending.get(message.id)?.(message); pending.delete(message.id); });
  let identity = 0;
  const ask = (method: string, params: unknown) => new Promise<any>((resolve, reject) => {
    const id = ++identity;
    const timer = setTimeout(() => reject(new Error(`${method} timed out: ${errors}`)), 9000);
    pending.set(id, message => { clearTimeout(timer); resolve(message); });
    child.stdin.write(JSON.stringify({ jsonrpc: "2.0", id, method, params }) + "\n");
  });
  await ask("initialize", { protocolVersion: "2025-06-18", capabilities: {}, clientInfo: { name: "inspection-test", version: "1" } });
  const listing = await ask("tools/list", {});
  assert.ok(listing.result.tools.some((tool: any) => tool.name === "memar_khayyam_inspect"));
  const uri = "file:///main.kh";
  const request = {
    uri, position: { line: 0, character: 4 },
    documents: [{ uri, text: 'tp Box in "middle"\n', version: 5 },
      { uri: "file:///middle.kh", text: 'tp Box in "target"\n' },
      { uri: "file:///target.kh", text: "// unsaved\ntp Box ab\n", version: 9 }],
    routes: [{ from: uri, address: "middle", to: "file:///middle.kh" },
      { from: "file:///middle.kh", address: "target", to: "file:///target.kh" }],
  };
  const response = await ask("tools/call", { name: "memar_khayyam_inspect", arguments: { request: JSON.stringify(request) } });
  assert.equal(response.result?.isError, false, JSON.stringify(response));
  const answer = JSON.parse(response.result.content[0].text);
  assert.equal(answer.state, "resolved");
  assert.equal(answer.snapshot.version, 5);
  assert.equal(answer.declaration.category, "ab");
  assert.equal(answer.declaration.snapshot.version, 9);
  assert.equal(answer.declaration.location.range.start.line, 1);
  assert.deepEqual(answer.declaration.provenance.map((hop: any) => hop.address), ["middle", "target"]);
  request.routes = [];
  const missing = await ask("tools/call", { name: "memar_khayyam_inspect", arguments: { request: JSON.stringify(request) } });
  const incomplete = JSON.parse(missing.result.content[0].text);
  assert.equal(incomplete.state, "incomplete");
  assert.equal(incomplete.declaration, undefined);
});
