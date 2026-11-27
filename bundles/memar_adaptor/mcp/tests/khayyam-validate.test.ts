/* For license and copyright information please see the LEGAL file in the code repository */
import assert from "node:assert/strict";
import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { spawnSync, type SpawnSyncReturns } from "node:child_process";
import { fileURLToPath } from "node:url";
import test from "node:test";

export const BUDGET_SECONDS = 30;
export const SUBJECT = "Validate_Source through generated Memar Adaptor MCP boundary";

test("generated memar_khayyam_validate validates virtual included sources and refuses stale changes", () => {
  const uri = "file:///main.kh";
  const request = {
    proposal: { uri, version: 2, wholeText: 'tp Box in "included"\n' },
    documents: [{ uri: "file:///included.kh", version: 3, text: "tp Box cp {\n" }],
    routes: [{ from: uri, address: "included", to: "file:///included.kh" }],
  };
  const messages = [
    { jsonrpc: "2.0", id: 1, method: "initialize", params: { protocolVersion: "2025-06-18", capabilities: {}, clientInfo: { name: "validation-test", version: "1" } } },
    { jsonrpc: "2.0", id: 2, method: "tools/list", params: {} },
    { jsonrpc: "2.0", id: 3, method: "tools/call", params: { name: "memar_khayyam_validate", arguments: { request: JSON.stringify(request) } } },
    { jsonrpc: "2.0", id: 4, method: "tools/call", params: { name: "memar_khayyam_validate", arguments: { request: JSON.stringify({ ...request, proposal: { uri, change: { base: { uri, hash: "sha256:stale", version: 1 }, edits: [] } } }) } } },
  ];
  const entry = fileURLToPath(new URL("../../cli/memar", import.meta.url));
  const state = mkdtempSync(join(tmpdir(), "memar-khayyam-validate-"));
  const env = { ...process.env, MEMAR_SERVER_STATE: state, MEMAR_SERVER_IDLE: "-1", MEMAR_NO_AUTO_UPDATE: "1" };
  let result: SpawnSyncReturns<string>;
  try {
    result = spawnSync(process.env.PYTHON ?? "C:/Users/omid/.local/bin/python3.11.exe", [entry, "mcp_worker"], {
      input: messages.map(value => JSON.stringify(value)).join("\n") + "\n", encoding: "utf8", timeout: 25000, env,
    });
  } finally {
    spawnSync(process.env.PYTHON ?? "C:/Users/omid/.local/bin/python3.11.exe", [entry, "resident_stop"], { encoding: "utf8", timeout: 15000, env });
    rmSync(state, { recursive: true, force: true });
  }
  assert.equal(result.status, 0, result.stderr);
  const replies = result.stdout.trim().split("\n").map(line => JSON.parse(line));
  assert.ok(replies.find(reply => reply.id === 2).result.tools.some((tool: any) => tool.name === "memar_khayyam_validate"));
  const response = replies.find(reply => reply.id === 3).result;
  assert.equal(response.isError, false, JSON.stringify(response));
  const answer = JSON.parse(response.content[0].text);
  assert.equal(answer.gateAccepted, false);
  assert.equal(answer.snapshot.version, 2);
  assert.equal(answer.typeSafetyEstablished, false);
  assert.ok(answer.diagnostics.some((fault: any) => fault.word === "unbalanced-block" && fault.source.uri === "file:///included.kh" && fault.source.version === 3));
  const stale = replies.find(reply => reply.id === 4).result;
  assert.equal(stale.isError, true);
  assert.match(stale.content.map((item: any) => item.text).join("\n"), /stale base/);
});
