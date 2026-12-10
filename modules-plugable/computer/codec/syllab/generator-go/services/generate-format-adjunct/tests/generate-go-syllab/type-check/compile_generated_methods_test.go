/* For license and copyright information please see the LEGAL file in the code repository */

package generate_tests

import (
	"errors"
	"go/ast"
	"go/parser"
	"go/token"
	"go/types"
	"strings"
	"testing"

	generator "../../.."
)

const BUDGET_SECONDS = 30

// Tier: Integration.
// Cost: zero subprocesses, no file writes, no clock waits.
// Process: generated Syllab methods type-check against the generated runtime API.
// Contract: generator-go/protocol/service-generate-go-syllab-methods.kh and
// generator-go/protocol/service-complete-go-syllab-methods.kh.
func TestGeneratedGoSyllabMethodsTypeCheckAgainstRuntimeContract(t *testing.T) {
	typeSource := "type Sample struct {\n" +
		"Flag bool\n" +
		"Count uint16 `syllab:\"order=big\"`\n" +
		"Ratio float64 `syllab:\"order=little\"`\n" +
		"Payload []byte `syllab:\"dynamic,index-width=2,length-width=4,index-order=little,length-order=big\"`\n" +
		"Text string `syllab:\"dynamic,index-width=1,length-width=2,index-order=big,length-order=little\"`\n" +
		"}"

	generated, err := generator.GenerateGoSyllabMethods(generator.GenerateGoSyllabMethodsRequest{
		GoType:            "package sample\n" + typeSource,
		TypeName:          "Sample",
		ReceiverName:      "sample",
		SyllabImportPath:  "example/internal/syllab",
		CopyDynamicValues: true,
	})
	if err != nil {
		t.Fatal(err)
	}

	fileSet := token.NewFileSet()
	file, err := parser.ParseFile(fileSet, "sample.go", generated+"\n"+typeSource, parser.AllErrors)
	if err != nil {
		t.Fatalf("generated Go source does not parse: %v", err)
	}
	binaryPackage := byteOrderPackage()
	config := types.Config{Importer: generatedRuntimeImporter{packages: map[string]*types.Package{
		"encoding/binary":         binaryPackage,
		"math":                    floatPackage(),
		"example/internal/syllab": syllabRuntimePackage(binaryPackage.Scope().Lookup("ByteOrder").Type()),
	}}}
	if _, err := config.Check("example/sample", fileSet, []*ast.File{file}, nil); err != nil {
		t.Fatalf("generated Go source does not type-check: %v\n%s", err, strings.TrimSpace(generated))
	}
}

type generatedRuntimeImporter struct {
	packages map[string]*types.Package
}

func (i generatedRuntimeImporter) Import(path string) (*types.Package, error) {
	pkg, found := i.packages[path]
	if !found {
		return nil, errors.New("unsupported test import")
	}
	return pkg, nil
}

func byteOrderPackage() *types.Package {
	pkg := types.NewPackage("encoding/binary", "binary")
	byteSlice := types.NewSlice(types.Typ[types.Byte])
	methods := []*types.Func{
		types.NewFunc(token.NoPos, pkg, "Uint16", signature([]types.Type{byteSlice}, []types.Type{types.Typ[types.Uint16]})),
		types.NewFunc(token.NoPos, pkg, "Uint32", signature([]types.Type{byteSlice}, []types.Type{types.Typ[types.Uint32]})),
		types.NewFunc(token.NoPos, pkg, "Uint64", signature([]types.Type{byteSlice}, []types.Type{types.Typ[types.Uint64]})),
		types.NewFunc(token.NoPos, pkg, "PutUint16", signature([]types.Type{byteSlice, types.Typ[types.Uint16]}, nil)),
		types.NewFunc(token.NoPos, pkg, "PutUint32", signature([]types.Type{byteSlice, types.Typ[types.Uint32]}, nil)),
		types.NewFunc(token.NoPos, pkg, "PutUint64", signature([]types.Type{byteSlice, types.Typ[types.Uint64]}, nil)),
	}
	byteOrder := types.NewInterfaceType(methods, nil).Complete()
	pkg.Scope().Insert(types.NewTypeName(token.NoPos, pkg, "ByteOrder", byteOrder))
	pkg.Scope().Insert(types.NewVar(token.NoPos, pkg, "LittleEndian", byteOrder))
	pkg.Scope().Insert(types.NewVar(token.NoPos, pkg, "BigEndian", byteOrder))
	pkg.MarkComplete()
	return pkg
}

func floatPackage() *types.Package {
	pkg := types.NewPackage("math", "math")
	for _, function := range []struct {
		name string
		args []types.Type
		out  types.Type
	}{
		{"Float32bits", []types.Type{types.Typ[types.Float32]}, types.Typ[types.Uint32]},
		{"Float32frombits", []types.Type{types.Typ[types.Uint32]}, types.Typ[types.Float32]},
		{"Float64bits", []types.Type{types.Typ[types.Float64]}, types.Typ[types.Uint64]},
		{"Float64frombits", []types.Type{types.Typ[types.Uint64]}, types.Typ[types.Float64]},
	} {
		pkg.Scope().Insert(types.NewFunc(token.NoPos, pkg, function.name, signature(function.args, []types.Type{function.out})))
	}
	pkg.MarkComplete()
	return pkg
}

func syllabRuntimePackage(byteOrder types.Type) *types.Package {
	pkg := types.NewPackage("example/internal/syllab", "syllab")
	uint64Type := types.Typ[types.Uint64]
	uint8Type := types.Typ[types.Uint8]
	byteSlice := types.NewSlice(types.Typ[types.Byte])
	errorType := types.Universe.Lookup("error").Type()
	for _, function := range []struct {
		name string
		args []types.Type
		out  []types.Type
	}{
		{"ReadWhole", []types.Type{byteSlice, uint64Type, uint8Type, byteOrder}, []types.Type{uint64Type, errorType}},
		{"WriteWhole", []types.Type{byteSlice, uint64Type, uint8Type, byteOrder, uint64Type}, []types.Type{errorType}},
		{"CheckSpan", []types.Type{byteSlice, uint64Type, uint64Type}, []types.Type{errorType}},
		{"CheckDisjointSpan", []types.Type{byteSlice, uint64Type, uint64Type, uint64Type, uint64Type}, []types.Type{errorType}},
		{"ReadSpan", []types.Type{byteSlice, uint64Type, uint64Type}, []types.Type{byteSlice, errorType}},
		{"WriteSpan", []types.Type{byteSlice, uint64Type, byteSlice}, []types.Type{uint64Type, errorType}},
		{"AddWhole", []types.Type{uint64Type, uint64Type}, []types.Type{uint64Type, errorType}},
	} {
		pkg.Scope().Insert(types.NewFunc(token.NoPos, pkg, function.name, signature(function.args, function.out)))
	}
	pkg.MarkComplete()
	return pkg
}

func signature(args []types.Type, results []types.Type) *types.Signature {
	parameters := make([]*types.Var, len(args))
	for index, argument := range args {
		parameters[index] = types.NewVar(token.NoPos, nil, "", argument)
	}
	outputs := make([]*types.Var, len(results))
	for index, result := range results {
		outputs[index] = types.NewVar(token.NoPos, nil, "", result)
	}
	return types.NewSignatureType(nil, nil, nil, types.NewTuple(parameters...), types.NewTuple(outputs...), false)
}
