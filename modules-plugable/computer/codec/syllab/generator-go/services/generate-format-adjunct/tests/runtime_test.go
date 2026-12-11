/* For license and copyright information please see the LEGAL file in the code repository */

package tests

import (
	"bytes"
	"encoding/binary"
	"math"
	"testing"

	generator ".."
)

// Tier: Unit.
// Cost: zero subprocesses, no file writes, no clock waits.
const BUDGET_SECONDS = 30

func TestReadWholeUsesExplicitOffsetAndOrder(t *testing.T) {
	source := []byte{0xEE, 0x34, 0x12, 0xDD}

	value, err := generator.ReadWhole(source, 1, 2, binary.LittleEndian)
	if err != nil {
		t.Fatal(err)
	}
	if value != 0x1234 {
		t.Fatalf("ReadWhole() = %#x, want %#x", value, uint64(0x1234))
	}

	value, err = generator.ReadWhole(source, 1, 2, binary.BigEndian)
	if err != nil {
		t.Fatal(err)
	}
	if value != 0x3412 {
		t.Fatalf("ReadWhole() = %#x, want %#x", value, uint64(0x3412))
	}
}

func TestReadWholeRejectsOutOfBoundsAndInvalidWidths(t *testing.T) {
	for _, test := range []struct {
		index uint64
		width uint8
	}{
		{index: 3, width: 2},
		{index: math.MaxUint64, width: 1},
		{index: 0, width: 0},
		{index: 0, width: 9},
	} {
		if _, err := generator.ReadWhole([]byte{1, 2, 3, 4}, test.index, test.width, binary.LittleEndian); err == nil {
			t.Fatalf("ReadWhole(%d, %d) succeeded", test.index, test.width)
		}
	}
}

func TestWriteWholeUsesExplicitOffsetAndRejectsOverflow(t *testing.T) {
	destination := []byte{0xEE, 0, 0, 0xDD}

	if err := generator.WriteWhole(destination, 1, 2, binary.BigEndian, 0x1234); err != nil {
		t.Fatal(err)
	}
	if !bytes.Equal(destination, []byte{0xEE, 0x12, 0x34, 0xDD}) {
		t.Fatalf("WriteWhole() = %x", destination)
	}
	if err := generator.WriteWhole(destination, 1, 1, binary.LittleEndian, 0x100); err == nil {
		t.Fatal("WriteWhole() accepted a value wider than its field")
	}
	if err := generator.WriteWhole(destination, 3, 2, binary.LittleEndian, 1); err == nil {
		t.Fatal("WriteWhole() accepted a truncated destination span")
	}
}

func TestReadSpanBoundsTheDeclaredSpan(t *testing.T) {
	source := []byte{0xEE, 1, 2, 3, 4, 0xDD}

	span, err := generator.ReadSpan(source, 1, 3)
	if err != nil {
		t.Fatal(err)
	}
	if !bytes.Equal(span, []byte{1, 2, 3}) {
		t.Fatalf("ReadSpan() = %x", span)
	}
	if cap(span) != len(span) {
		t.Fatalf("ReadSpan() cap = %d, want span length %d", cap(span), len(span))
	}
	span = append(span, 0xFF)
	if source[4] != 4 {
		t.Fatalf("appending to ReadSpan() changed the following byte: %x", source)
	}
	for _, test := range []struct {
		index  uint64
		length uint64
	}{
		{index: 1, length: 6},
		{index: math.MaxUint64, length: 1},
		{index: 7, length: 0},
	} {
		if _, err := generator.ReadSpan(source, test.index, test.length); err == nil {
			t.Fatalf("ReadSpan(%d, %d) succeeded", test.index, test.length)
		}
	}
}

func TestWriteSpanUsesExplicitHeapPosition(t *testing.T) {
	destination := []byte{0xEE, 0, 0, 0, 0xDD}

	next, err := generator.WriteSpan(destination, 1, []byte{7, 8})
	if err != nil {
		t.Fatal(err)
	}
	if next != 3 {
		t.Fatalf("WriteSpan() next = %d, want 3", next)
	}
	if !bytes.Equal(destination, []byte{0xEE, 7, 8, 0, 0xDD}) {
		t.Fatalf("WriteSpan() = %x", destination)
	}
	if _, err := generator.WriteSpan(destination, math.MaxUint64, []byte{1}); err == nil {
		t.Fatal("WriteSpan() accepted an overflowing destination position")
	}
}

func TestAddWholeRejectsOverflow(t *testing.T) {
	if value, err := generator.AddWhole(40, 2); err != nil || value != 42 {
		t.Fatalf("AddWhole(40, 2) = %d, %v", value, err)
	}
	if _, err := generator.AddWhole(math.MaxUint64, 1); err == nil {
		t.Fatal("AddWhole() accepted overflow")
	}
}

func TestCheckSpanValidatesExplicitBufferRegion(t *testing.T) {
	buffer := []byte{1, 2, 3, 4}
	if err := generator.CheckSpan(buffer, 1, 3); err != nil {
		t.Fatalf("CheckSpan() rejected a span ending at the buffer boundary: %v", err)
	}
	for _, test := range []struct {
		index  uint64
		length uint64
	}{
		{index: 3, length: 2},
		{index: math.MaxUint64, length: 1},
		{index: 5, length: 0},
	} {
		if err := generator.CheckSpan(buffer, test.index, test.length); err == nil {
			t.Errorf("CheckSpan(%d, %d) succeeded outside the buffer", test.index, test.length)
		}
	}
}
