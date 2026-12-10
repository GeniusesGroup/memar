/* For license and copyright information please see the LEGAL file in the code repository */

package disjoint_span_tests

import (
	"testing"

	generator "../.."
)

// Tier: Unit.
// Cost: zero subprocesses, no file writes, no clock waits.
const BUDGET_SECONDS = 30

func TestCheckDisjointSpanRejectsHeapOverlapWithStack(t *testing.T) {
	buffer := make([]byte, 12)
	cases := []struct {
		name       string
		stackIndex uint64
		stackSize  uint64
		heapIndex  uint64
		heapSize   uint64
		wantError  bool
	}{
		{name: "adjacent", stackIndex: 0, stackSize: 8, heapIndex: 8, heapSize: 4},
		{name: "separate before", stackIndex: 4, stackSize: 8, heapIndex: 0, heapSize: 4},
		{name: "empty heap", stackIndex: 2, stackSize: 8, heapIndex: 5, heapSize: 0},
		{name: "overlap", stackIndex: 0, stackSize: 8, heapIndex: 7, heapSize: 2, wantError: true},
		{name: "outside", stackIndex: 0, stackSize: 8, heapIndex: 11, heapSize: 2, wantError: true},
	}
	for _, item := range cases {
		t.Run(item.name, func(t *testing.T) {
			err := generator.CheckDisjointSpan(buffer, item.stackIndex, item.stackSize, item.heapIndex, item.heapSize)
			if item.wantError && err == nil {
				t.Fatal("CheckDisjointSpan accepted an overlapping or out-of-bounds span")
			}
			if !item.wantError && err != nil {
				t.Fatalf("CheckDisjointSpan rejected valid spans: %v", err)
			}
		})
	}
}
