/* For license and copyright information please see the LEGAL file in the code repository */

package generate_tests

import (
	"go/parser"
	"go/token"
	"strings"
	"testing"

	generator "../.."
)

// Tier: Unit.
// Cost: zero subprocesses, no file writes, no clock waits.
const BUDGET_SECONDS = 30

func TestGenerateGoSyllabMethodsUsesDeclaredFieldCodecsAndCurrentContract(t *testing.T) {
	source := "package sample\ntype Sample struct {\n" +
		"ID uint64 `syllab:\"order=big\"`\n" +
		"Payload []byte `syllab:\"dynamic,index-width=2,length-width=4,index-order=little,length-order=big\"`\n" +
		"Ignored []byte `syllab:\"-\"`\n" +
		"}\n"

	generated, err := generator.GenerateGoSyllabMethods(generator.GenerateGoSyllabMethodsRequest{
		GoType:            source,
		TypeName:          "Sample",
		ReceiverName:      "sample",
		SyllabImportPath:  "example/internal/syllab",
		CopyDynamicValues: true,
	})
	if err != nil {
		t.Fatal(err)
	}

	if _, err := parser.ParseFile(token.NewFileSet(), "generated.go", generated, parser.AllErrors); err != nil {
		t.Fatalf("generated code does not parse: %v", err)
	}

	for _, expected := range []string{
		"CheckSyllab(source_Buffer []byte, stackIndex uint64) error",
		"DecodeSyllab(source_Buffer []byte, stackIndex uint64) error",
		"EncodeSyllab(destination_Buffer []byte, stackIndex uint64, heapIndex uint64)",
		"syllab.CheckDisjointSpan(source_Buffer",
		"syllab.CheckDisjointSpan(destination_Buffer",
		"Get__SerializationLength()",
		"Get__Syllab_Stack_Length()",
		"Get__Syllab_Heap_Length()",
		"stackIndex+8",
		"stackIndex+10",
		"return 14",
		"sample.Payload",
	} {
		if !strings.Contains(generated, expected) {
			t.Errorf("generated code does not contain %q", expected)
		}
	}
	if strings.Contains(generated, "sample.Ignored") {
		t.Error("generated code includes an excluded field")
	}

	if !strings.Contains(generated, "syllab.CheckDisjointSpan(destination_Buffer") {
		t.Error("encoder validates destination Stack and Heap regions through the shared disjoint-span check")
	}
	if strings.Contains(generated, "ReadSpan(destination_Buffer") {
		t.Error("encoder must not use a read operation to validate its destination")
	}
}

func TestGenerateGoSyllabMethodsRejectsUndeclaredRepresentation(t *testing.T) {
	source := "package sample\ntype Sample struct { Value uint32 }\n"
	_, err := generator.GenerateGoSyllabMethods(generator.GenerateGoSyllabMethodsRequest{
		GoType:           source,
		TypeName:         "Sample",
		ReceiverName:     "sample",
		SyllabImportPath: "example/internal/syllab",
	})
	if err == nil {
		t.Fatal("generator accepted a multi-byte field without a declared byte order")
	}
}

func TestGenerateGoSyllabMethodsRejectsArchitectureSizedIntegers(t *testing.T) {
	source := "package sample\ntype Sample struct { Value int }\n"
	_, err := generator.GenerateGoSyllabMethods(generator.GenerateGoSyllabMethodsRequest{
		GoType:           source,
		TypeName:         "Sample",
		ReceiverName:     "sample",
		SyllabImportPath: "example/internal/syllab",
	})
	if err == nil {
		t.Fatal("generator accepted architecture-sized int")
	}
}
