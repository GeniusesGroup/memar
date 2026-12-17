/* For license and copyright information please see the LEGAL file in the code repository */

import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";

import { analyze, type SourceResolver } from "../src/frontend.ts";
import type { RefusalReason } from "../src/sr.ts";

const BUDGET_SECONDS = 30;
const TIER = "integration";
const COST = { subprocesses: 0, writes_files: false, clock_waits: false };
const SUBJECT = "Khayyam repository declaration acceptance matrix";
const options = { timeout: BUDGET_SECONDS * 1000 };
const REPOSITORY = new URL("../../../../", import.meta.url);

const archive = (relative: string): string =>
  readFileSync(new URL(relative, REPOSITORY), "utf8");

const archiveSourceResolver: SourceResolver = {
  read: (uri) => {
    try {
      return readFileSync(new URL(uri, REPOSITORY), "utf8");
    } catch {
      return undefined;
    }
  },
};

const ARCHIVE_EXPECTATIONS: ReadonlyArray<
  readonly [string, "accept" | "refuse", RefusalReason?]
> = [
  ["modules/computer/memory/reference/weak.kh", "refuse", "keyword-as-identifier"],
  ["modules/process/control-flow/protocol/if.kh", "refuse"],
  ["modules/process/scheduler/protocol/blocking.kh", "accept"],
  ["modules/process/scheduler/protocol/deadline.kh", "accept"],
  ["modules/process/scheduler/protocol/importance.kh", "accept"],
  ["modules/process/scheduler/protocol/preemptive-worker.kh", "accept"],
  ["modules/process/scheduler/protocol/scheduler.kh", "accept"],
  ["modules/process/scheduler/primitive/time-slice.kh", "accept"],
  ["modules/process/scheduler/protocol/timeout.kh", "accept"],
  ["modules/process/scheduler/protocol/wait-condition.kh", "accept"],
  ["modules/process/scheduler/protocol/weight.kh", "accept"],
  ["modules/process/scheduler/protocol/weight.observers.kh", "accept"],
  ["modules/process/scheduler/protocol/work-unit.kh", "accept"],
  ["modules/process/scheduler/protocol/worker.kh", "accept"],
  ["modules/process/scheduler/primitive/weight.kh", "accept"],
  ["modules/computer/hardware/cpu/thread/protocol/thread-status.kh", "accept"],
  ["modules/computer/hardware/cpu/thread/primitive/thread-status.kh", "accept"],
  ["modules/computer/hardware/cpu/thread/protocol/thread.kh", "accept"],
  ["modules/computer/hardware/cpu/thread/protocol/native-thread.kh", "accept"],
  ["modules/computer/hardware/cpu/thread/protocol/id.kh", "accept"],
  ["modules/computer/hardware/cpu/thread/protocol/id.observers.kh", "accept"],
  ["modules/computer/hardware/cpu/process/process.kh", "accept"],
  ["modules/computer/hardware/cpu/process/protocol/address-space.kh", "accept"],
  ["modules/process/scheduler/adapters/cpu-worker.kh", "accept"],
  ["modules/process/scheduler/workerpool.kh", "accept"],
  ["modules/net/protocol/network-deadline.kh", "accept"],
  ["modules/net/protocol/network-timeout.kh", "accept"],
  ["modules/computer/memory/protocol/heap-residency.kh", "accept"],
  ["modules/process/diagnostics/protocol/stack-trace.kh", "accept"],
  ["modules/process/scheduler/protocol/work-assignment.kh", "accept"],
  ["modules/process/scheduler/protocol/work-unit-wait.kh", "accept"],
  ["modules/process/scheduler/protocol/work-state.kh", "accept"],
  ["modules/process/scheduler/protocol/worker-identifier.kh", "accept"],
  ["modules/process/scheduler/protocol/work-unit-identifier.kh", "accept"],
  ["modules/process/scheduler/protocol/scheduling-policy.kh", "accept"],
  ["modules/process/scheduler/protocol/scheduling-key.kh", "accept"],
  ["modules/process/scheduler/protocol/work-unit-identifier.observers.kh", "accept"],
  ["modules/process/scheduler/protocol/worker-identifier.observers.kh", "accept"],
  ["modules/process/scheduler/protocol/work-state.observers.kh", "accept"],
  ["modules/process/scheduler/protocol/worker-state.kh", "accept"],
  ["modules/process/scheduler/protocol/worker-state.observers.kh", "accept"],
  ["modules/process/scheduler/protocol/work-unit-identifiers.kh", "accept"],
  ["modules/process/scheduler/protocol/work-unit-identifiers.observers.kh", "accept"],
  ["modules/process/scheduler/protocol/worker-identifiers.kh", "accept"],
  ["modules/process/scheduler/protocol/worker-identifiers.observers.kh", "accept"],
  ["modules/process/scheduler/protocol/work-snapshot.kh", "accept"],
  ["modules/process/scheduler/protocol/worker-snapshot.kh", "accept"],
  ["modules/process/scheduler/services/get-work-unit/protocol/get-work-unit.kh", "accept"],
  ["modules/process/scheduler/services/get-work-unit/protocol/request.kh", "accept"],
  ["modules/process/scheduler/services/get-work-unit/protocol/response.kh", "accept"],
  ["modules/process/scheduler/services/get-work-unit/protocol/request.observers.kh", "accept"],
  ["modules/process/scheduler/services/get-work-unit/protocol/request.observers.implements.kh", "accept"],
  ["modules/process/scheduler/services/get-work-unit/protocol/response.observers.kh", "accept"],
  ["modules/process/scheduler/services/get-work-unit/protocol/response.observers.implements.kh", "accept"],
  ["modules/process/scheduler/services/get-worker/protocol/get-worker.kh", "accept"],
  ["modules/process/scheduler/services/get-worker/protocol/request.kh", "accept"],
  ["modules/process/scheduler/services/get-worker/protocol/response.kh", "accept"],
  ["modules/process/scheduler/services/get-worker/protocol/request.observers.kh", "accept"],
  ["modules/process/scheduler/services/get-worker/protocol/request.observers.implements.kh", "accept"],
  ["modules/process/scheduler/services/get-worker/protocol/response.observers.kh", "accept"],
  ["modules/process/scheduler/services/get-worker/protocol/response.observers.implements.kh", "accept"],
  ["modules/process/scheduler/services/list-work-units-by-state/protocol/list-work-units-by-state.kh", "accept"],
  ["modules/process/scheduler/services/list-work-units-by-state/protocol/request.kh", "accept"],
  ["modules/process/scheduler/services/list-work-units-by-state/protocol/response.kh", "accept"],
  ["modules/process/scheduler/services/list-work-units-by-state/protocol/request.observers.kh", "accept"],
  ["modules/process/scheduler/services/list-work-units-by-state/protocol/request.observers.implements.kh", "accept"],
  ["modules/process/scheduler/services/list-work-units-by-state/protocol/response.observers.kh", "accept"],
  ["modules/process/scheduler/services/list-work-units-by-state/protocol/response.observers.implements.kh", "accept"],
  ["modules/process/scheduler/services/list-workers-by-state/protocol/list-workers-by-state.kh", "accept"],
  ["modules/process/scheduler/services/list-workers-by-state/protocol/request.kh", "accept"],
  ["modules/process/scheduler/services/list-workers-by-state/protocol/response.kh", "accept"],
  ["modules/process/scheduler/services/list-workers-by-state/protocol/request.observers.kh", "accept"],
  ["modules/process/scheduler/services/list-workers-by-state/protocol/request.observers.implements.kh", "accept"],
  ["modules/process/scheduler/services/list-workers-by-state/protocol/response.observers.kh", "accept"],
  ["modules/process/scheduler/services/list-workers-by-state/protocol/response.observers.implements.kh", "accept"],
  ["modules/process/scheduler/protocol/scheduler-identifier.kh", "accept"],
  ["modules/process/scheduler/protocol/work-snapshot.observers.kh", "accept"],
  ["modules/process/scheduler/protocol/worker-snapshot.observers.kh", "accept"],
  ["modules/process/scheduler/primitive/work-state.kh", "accept"],
  ["modules/computer/hardware/cpu/protocol/logical-processor.kh", "accept"],
  ["modules/computer/hardware/cpu/protocol/processor-context.kh", "accept"],
  ["modules/computer/hardware/cpu/thread/protocol/wait-reason.kh", "accept"],
  ["modules/process/sync/protocol/wait-list.kh", "accept"],
  ["modules/math/type-capsule/protocol/life_cycle.kh", "accept"],
  ["modules/process/control-flow/protocol/panic-recovery.kh", "accept"],
  ["modules/process/control-flow/protocol/panic.kh", "accept"],
  ["modules/process/control-flow/protocol/halt.kh", "accept"],
  ["modules/process/control-flow/protocol/panic-boundary.kh", "accept"],
  ["modules/process/control-flow/protocol/flow-context.kh", "accept"],
  ["modules/process/control-flow/protocol/flow-execution-id.kh", "accept"],
  ["modules/process/control-flow/protocol/flow-scope.kh", "accept"],
  ["modules/time/duration/nano-in-second.kh", "accept"],
  ["modules/math/type/protocol/identifiers.kh", "accept"],
  ["modules/math/type/protocol/types.kh", "accept"],
  ["modules/computer/hash_table/protocol/accessor.kh", "accept"],
  ["modules/net/srpc/protocol/srpc.kh", "accept"],
  ["modules/math/number/primitive/r32.kh", "accept"],
  ["modules/process/scheduler/config/config-scheduler-max-time-slice.eng.kh", "accept"],
  ["modules/process/scheduler/config/config-scheduler-max-time-slice.kh", "accept"],
  ["modules/process/scheduler/config/config-scheduler-selection-policy.eng.kh", "accept"],
  ["modules/process/scheduler/config/config-scheduler-selection-policy.kh", "accept"],
  ["modules/process/scheduler/config/config-scheduler-unfinished-queue-policy.eng.kh", "accept"],
  ["modules/process/scheduler/config/config-scheduler-unfinished-queue-policy.kh", "accept"],
  ["modules/process/scheduler/edges/work-assignment-record/protocol/work-assignment-record.kh", "accept"],
  ["modules/process/scheduler/edges/work-unit-request/protocol/work-unit-request.kh", "accept"],
  ["modules/process/scheduler/edges/worker-hardware/protocol/worker-hardware.kh", "accept"],
  ["modules/process/scheduler/primitive/scheduling-order.kh", "accept"],
  ["modules/process/scheduler/primitive/unfinished-queue-policy.kh", "accept"],
  ["modules/process/scheduler/protocol/scheduler-identifier.observers.kh", "accept"],
  ["modules/process/scheduler/protocol/work-assignment-records.kh", "accept"],
  ["modules/process/scheduler/protocol/work-assignment-records.observers.kh", "accept"],
  ["modules/process/scheduler/protocol/worker-capabilities.kh", "accept"],
  ["modules/process/scheduler/protocol/work-unit-page.kh", "accept"],
  ["modules/process/scheduler/protocol/worker-page.kh", "accept"],
  ["modules/process/scheduler/edges/work-registration-record/protocol/work-registration-record.kh", "accept"],
  ["modules/process/scheduler/protocol/work-registration-records.kh", "accept"],
  ["modules/process/scheduler/protocol/work-registration-records.observers.kh", "accept"],
];

for (const [path, expected, reason] of ARCHIVE_EXPECTATIONS) {
  test(`archive ${path} is ${expected}ed`, options, () => {
    const result = analyze(path, archive(path), archiveSourceResolver);
    assert.equal(
      result.outcome,
      expected,
      result.outcome === "refuse" ? `refused as ${result.reason} at line ${result.line}` : "",
    );
    if (reason === undefined || result.outcome !== "refuse") return;
    assert.equal(result.reason, reason, result.reason);
  });
}

test("every accept row of the matrix is a file that declares something", options, () => {
  for (const [path, expected] of ARCHIVE_EXPECTATIONS) {
    if (expected !== "accept") continue;
    assert.match(archive(path), /^tp\s/m, `${path} declares nothing, so accepting it proves nothing`);
  }
});
