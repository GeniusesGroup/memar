/* For license and copyright information please see the LEGAL file in the code repository */

package generator

import (
	"bytes"
	"fmt"
	"go/ast"
	"go/format"
	"go/parser"
	"go/token"
	"reflect"
	"strconv"
	"strings"
)

type GenerateGoSyllabMethodsRequest struct {
	GoType            string
	TypeName          string
	ReceiverName      string
	SyllabImportPath  string
	CopyDynamicValues bool
}

type generatedField struct {
	name        string
	typeName    string
	kind        string
	offset      uint64
	width       uint8
	order       string
	indexWidth  uint8
	lengthWidth uint8
	indexOrder  string
	lengthOrder string
}

type generatedImports struct {
	binary bool
	math   bool
}

func GenerateGoSyllabMethods(req GenerateGoSyllabMethodsRequest) (string, error) {
	if !token.IsIdentifier(req.TypeName) || !token.IsIdentifier(req.ReceiverName) || req.SyllabImportPath == "" {
		return "", fmt.Errorf("TypeName, ReceiverName, and SyllabImportPath must be valid")
	}
	parsed, err := parser.ParseFile(token.NewFileSet(), "type.go", req.GoType, parser.AllErrors)
	if err != nil {
		return "", err
	}
	var structure *ast.StructType
	for _, declaration := range parsed.Decls {
		general, ok := declaration.(*ast.GenDecl)
		if !ok {
			continue
		}
		for _, spec := range general.Specs {
			typeSpec, ok := spec.(*ast.TypeSpec)
			if !ok || typeSpec.Name.Name != req.TypeName {
				continue
			}
			structure, ok = typeSpec.Type.(*ast.StructType)
			if !ok {
				return "", fmt.Errorf("type %s is not a struct", req.TypeName)
			}
			break
		}
		if structure != nil {
			break
		}
	}
	if structure == nil {
		return "", fmt.Errorf("type %s was not found", req.TypeName)
	}
	fields, stackLength, imports, err := analyzeFields(structure)
	if err != nil {
		return "", err
	}
	return renderMethods(req, fields, stackLength, imports, parsed.Name.Name)
}

func analyzeFields(structure *ast.StructType) ([]generatedField, uint64, generatedImports, error) {
	fields := make([]generatedField, 0, len(structure.Fields.List))
	var stackLength uint64
	var imports generatedImports
	for _, field := range structure.Fields.List {
		if len(field.Names) == 0 {
			return nil, 0, imports, fmt.Errorf("embedded fields are not supported")
		}
		attributes, err := fieldAttributes(field.Tag)
		if err != nil {
			return nil, 0, imports, err
		}
		if attributes["skip"] == "true" {
			continue
		}
		for _, name := range field.Names {
			if !name.IsExported() {
				return nil, 0, imports, fmt.Errorf("field %s is not exported", name.Name)
			}
			entry, err := analyzeField(name.Name, field.Type, attributes)
			if err != nil {
				return nil, 0, imports, fmt.Errorf("field %s: %w", name.Name, err)
			}
			entry.offset = stackLength
			fieldWidth := uint64(entry.width)
			if fieldWidth > 0 {
				imports.binary = true
			}
			if entry.kind == "dynamic-bytes" || entry.kind == "dynamic-string" {
				fieldWidth = uint64(entry.indexWidth) + uint64(entry.lengthWidth)
				imports.binary = true
			}
			stackLength, err = AddWhole(stackLength, fieldWidth)
			if err != nil {
				return nil, 0, imports, err
			}
			if entry.order != "" || entry.indexOrder != "" || entry.lengthOrder != "" {
				imports.binary = true
			}
			if entry.kind == "float32" || entry.kind == "float64" {
				imports.math = true
			}
			fields = append(fields, entry)
		}
	}
	return fields, stackLength, imports, nil
}

func fieldAttributes(tag *ast.BasicLit) (map[string]string, error) {
	attributes := map[string]string{}
	if tag == nil {
		return attributes, nil
	}
	raw, err := strconv.Unquote(tag.Value)
	if err != nil {
		return nil, err
	}
	value := reflect.StructTag(raw).Get("syllab")
	if value == "-" {
		attributes["skip"] = "true"
		return attributes, nil
	}
	for _, item := range strings.Split(value, ",") {
		if item == "" {
			continue
		}
		pair := strings.SplitN(item, "=", 2)
		if len(pair) == 1 {
			attributes[pair[0]] = "true"
			continue
		}
		if pair[0] == "" || pair[1] == "" {
			return nil, fmt.Errorf("invalid syllab field tag %q", value)
		}
		if _, exists := attributes[pair[0]]; exists {
			return nil, fmt.Errorf("duplicate syllab field tag %q", pair[0])
		}
		attributes[pair[0]] = pair[1]
	}
	return attributes, nil
}

func analyzeField(name string, expression ast.Expr, attributes map[string]string) (generatedField, error) {
	field := generatedField{name: name}
	if identifier, ok := expression.(*ast.Ident); ok && identifier.Name == "string" {
		return analyzeDynamicField(field, attributes, "dynamic-string")
	}
	if slice, ok := expression.(*ast.ArrayType); ok && slice.Len == nil {
		element, isIdentifier := slice.Elt.(*ast.Ident)
		if isIdentifier && (element.Name == "byte" || element.Name == "uint8") {
			return analyzeDynamicField(field, attributes, "dynamic-bytes")
		}
		return field, fmt.Errorf("only []byte and []uint8 dynamic slices are supported")
	}
	if identifier, ok := expression.(*ast.Ident); ok {
		field.typeName = identifier.Name
		switch identifier.Name {
		case "bool", "byte", "uint8":
			field.kind, field.width = identifier.Name, 1
		case "int8":
			field.kind, field.width = "int8", 1
		case "int16", "uint16":
			field.kind, field.width = identifier.Name, 2
		case "int32", "uint32", "float32":
			field.kind, field.width = identifier.Name, 4
		case "int64", "uint64", "float64":
			field.kind, field.width = identifier.Name, 8
		case "int", "uint", "uintptr":
			return field, fmt.Errorf("architecture-sized %s has no fixed Syllab representation", identifier.Name)
		default:
			return field, fmt.Errorf("Go type %s has no declared Syllab field codec", identifier.Name)
		}
		if field.width > 1 {
			order, exists := attributes["order"]
			if !exists {
				return field, fmt.Errorf("multi-byte scalar must declare order=little or order=big")
			}
			if order != "little" && order != "big" {
				return field, fmt.Errorf("unsupported byte order %q", order)
			}
			field.order = order
			for key := range attributes {
				if key != "order" {
					return field, fmt.Errorf("unknown scalar field tag %q", key)
				}
			}
		} else if len(attributes) != 0 {
			return field, fmt.Errorf("one-byte scalar accepts no representation tag")
		}
		return field, nil
	}
	return field, fmt.Errorf("unsupported Go field type")
}

func analyzeDynamicField(field generatedField, attributes map[string]string, kind string) (generatedField, error) {
	if attributes["dynamic"] != "true" {
		return field, fmt.Errorf("dynamic value must declare dynamic")
	}
	var err error
	field.indexWidth, err = parseWidth(attributes, "index-width")
	if err != nil {
		return field, err
	}
	field.lengthWidth, err = parseWidth(attributes, "length-width")
	if err != nil {
		return field, err
	}
	field.indexOrder = attributes["index-order"]
	field.lengthOrder = attributes["length-order"]
	if field.indexOrder != "little" && field.indexOrder != "big" {
		return field, fmt.Errorf("dynamic value must declare index-order=little or index-order=big")
	}
	if field.lengthOrder != "little" && field.lengthOrder != "big" {
		return field, fmt.Errorf("dynamic value must declare length-order=little or length-order=big")
	}
	for key := range attributes {
		switch key {
		case "dynamic", "index-width", "length-width", "index-order", "length-order":
		default:
			return field, fmt.Errorf("unknown dynamic field tag %q", key)
		}
	}
	field.kind = kind
	return field, nil
}

func parseWidth(attributes map[string]string, key string) (uint8, error) {
	value, exists := attributes[key]
	if !exists {
		return 0, fmt.Errorf("dynamic value must declare %s", key)
	}
	parsed, err := strconv.ParseUint(value, 10, 8)
	if err != nil || parsed == 0 || parsed > 8 {
		return 0, fmt.Errorf("%s must be in the range 1..8", key)
	}
	return uint8(parsed), nil
}

func renderMethods(req GenerateGoSyllabMethodsRequest, fields []generatedField, stackLength uint64, imports generatedImports, packageName string) (string, error) {
	var output bytes.Buffer
	fmt.Fprintf(&output, "package %s\n\n", packageName)
	fmt.Fprintln(&output, "import (")
	if imports.binary {
		fmt.Fprintln(&output, "	"+strconv.Quote("encoding/binary"))
	}
	if imports.math {
		fmt.Fprintln(&output, "	"+strconv.Quote("math"))
	}
	fmt.Fprintf(&output, "	syllab %q\n", req.SyllabImportPath)
	fmt.Fprintln(&output, ")")
	fmt.Fprintln(&output)
	renderCheck(&output, req, fields, stackLength)
	renderDecode(&output, req, fields)
	renderEncode(&output, req, fields, stackLength)
	renderLengths(&output, req, fields, stackLength)
	formatted, err := format.Source(output.Bytes())
	if err != nil {
		return "", fmt.Errorf("format generated Syllab methods: %w", err)
	}
	return string(formatted), nil
}

func renderCheck(output *bytes.Buffer, req GenerateGoSyllabMethodsRequest, fields []generatedField, stackLength uint64) {
	fmt.Fprintf(output, "func (%s *%s) CheckSyllab(source_Buffer []byte, stackIndex uint64) error {\n", req.ReceiverName, req.TypeName)
	fmt.Fprintf(output, "if err := syllab.CheckSpan(source_Buffer, stackIndex, %d); err != nil { return err }\n", stackLength)
	for _, field := range fields {
		if field.kind != "dynamic-bytes" && field.kind != "dynamic-string" {
			continue
		}
		fmt.Fprintf(output, "index_%s, err := syllab.ReadWhole(source_Buffer, stackIndex+%d, %d, %s); if err != nil { return err }\n", field.name, field.offset, field.indexWidth, fieldOrder(field.indexOrder))
		fmt.Fprintf(output, "length_%s, err := syllab.ReadWhole(source_Buffer, stackIndex+%d, %d, %s); if err != nil { return err }\n", field.name, field.offset+uint64(field.indexWidth), field.lengthWidth, fieldOrder(field.lengthOrder))
		fmt.Fprintf(output, "if _, err := syllab.ReadSpan(source_Buffer, index_%s, length_%s); err != nil { return err }\n", field.name, field.name)
	}
	fmt.Fprintln(output, "return nil")
	fmt.Fprintln(output, "}")
	fmt.Fprintln(output)
}

func renderDecode(output *bytes.Buffer, req GenerateGoSyllabMethodsRequest, fields []generatedField) {
	fmt.Fprintf(output, "func (%s *%s) DecodeSyllab(source_Buffer []byte, stackIndex uint64) error {\n", req.ReceiverName, req.TypeName)
	fmt.Fprintf(output, "if err := %s.CheckSyllab(source_Buffer, stackIndex); err != nil { return err }\n", req.ReceiverName)
	for _, field := range fields {
		position := fmt.Sprintf("stackIndex+%d", field.offset)
		if field.kind == "dynamic-bytes" || field.kind == "dynamic-string" {
			fmt.Fprintf(output, "index_%s, err := syllab.ReadWhole(source_Buffer, %s, %d, %s); if err != nil { return err }\n", field.name, position, field.indexWidth, fieldOrder(field.indexOrder))
			fmt.Fprintf(output, "length_%s, err := syllab.ReadWhole(source_Buffer, stackIndex+%d, %d, %s); if err != nil { return err }\n", field.name, field.offset+uint64(field.indexWidth), field.lengthWidth, fieldOrder(field.lengthOrder))
			fmt.Fprintf(output, "value_%s, err := syllab.ReadSpan(source_Buffer, index_%s, length_%s); if err != nil { return err }\n", field.name, field.name, field.name)
			if field.kind == "dynamic-string" {
				fmt.Fprintf(output, "%s.%s = string(value_%s)\n", req.ReceiverName, field.name, field.name)
			} else if req.CopyDynamicValues {
				fmt.Fprintf(output, "%s.%s = append([]byte(nil), value_%s...)\n", req.ReceiverName, field.name, field.name)
			} else {
				fmt.Fprintf(output, "%s.%s = value_%s\n", req.ReceiverName, field.name, field.name)
			}
			continue
		}
		fmt.Fprintf(output, "value_%s, err := syllab.ReadWhole(source_Buffer, %s, %d, %s); if err != nil { return err }\n", field.name, position, field.width, fieldOrder(field.order))
		fmt.Fprintf(output, "%s.%s = %s\n", req.ReceiverName, field.name, decodeExpression(field))
	}
	fmt.Fprintln(output, "return nil")
	fmt.Fprintln(output, "}")
	fmt.Fprintln(output)
}

func renderEncode(output *bytes.Buffer, req GenerateGoSyllabMethodsRequest, fields []generatedField, stackLength uint64) {
	fmt.Fprintf(output, "func (%s *%s) EncodeSyllab(destination_Buffer []byte, stackIndex uint64, heapIndex uint64) (freeHeapIndex uint64, err error) {\n", req.ReceiverName, req.TypeName)
	fmt.Fprintf(output, "if err = syllab.CheckSpan(destination_Buffer, stackIndex, %d); err != nil { return heapIndex, err }\n", stackLength)
	fmt.Fprintf(output, "heapLength, err := %s.Get__Syllab_Heap_Length(); if err != nil { return heapIndex, err }\n", req.ReceiverName)
	fmt.Fprintln(output, "if err = syllab.CheckSpan(destination_Buffer, heapIndex, heapLength); err != nil { return heapIndex, err }")
	fmt.Fprintln(output, "freeHeapIndex = heapIndex")
	for _, field := range fields {
		position := fmt.Sprintf("stackIndex+%d", field.offset)
		if field.kind == "dynamic-bytes" || field.kind == "dynamic-string" {
			dataExpression := req.ReceiverName + "." + field.name
			if field.kind == "dynamic-string" {
				dataExpression = "[]byte(" + dataExpression + ")"
			}
			fmt.Fprintf(output, "data_%s := %s\n", field.name, dataExpression)
			fmt.Fprintf(output, "if err = syllab.WriteWhole(destination_Buffer, %s, %d, %s, freeHeapIndex); err != nil { return heapIndex, err }\n", position, field.indexWidth, fieldOrder(field.indexOrder))
			fmt.Fprintf(output, "if err = syllab.WriteWhole(destination_Buffer, stackIndex+%d, %d, %s, uint64(len(data_%s))); err != nil { return heapIndex, err }\n", field.offset+uint64(field.indexWidth), field.lengthWidth, fieldOrder(field.lengthOrder), field.name)
			fmt.Fprintf(output, "freeHeapIndex, err = syllab.WriteSpan(destination_Buffer, freeHeapIndex, data_%s); if err != nil { return heapIndex, err }\n", field.name)
			continue
		}
		value := encodeExpression(req.ReceiverName+"."+field.name, field)
		if field.kind == "bool" {
			fmt.Fprintf(output, "value_%s := uint64(0); if %s.%s { value_%s = 1 }\n", field.name, req.ReceiverName, field.name, field.name)
			value = "value_" + field.name
		}
		fmt.Fprintf(output, "if err = syllab.WriteWhole(destination_Buffer, %s, %d, %s, %s); err != nil { return heapIndex, err }\n", position, field.width, fieldOrder(field.order), value)
	}
	fmt.Fprintln(output, "return freeHeapIndex, nil")
	fmt.Fprintln(output, "}")
	fmt.Fprintln(output)
}

func renderLengths(output *bytes.Buffer, req GenerateGoSyllabMethodsRequest, fields []generatedField, stackLength uint64) {
	fmt.Fprintf(output, "func (%s *%s) Get__Syllab_Stack_Length() uint64 { return %d }\n\n", req.ReceiverName, req.TypeName, stackLength)
	fmt.Fprintf(output, "func (%s *%s) Get__Syllab_Heap_Length() (uint64, error) {\n", req.ReceiverName, req.TypeName)
	hasDynamic := false
	for _, field := range fields {
		if field.kind == "dynamic-bytes" || field.kind == "dynamic-string" {
			hasDynamic = true
			break
		}
	}
	if hasDynamic {
		fmt.Fprintln(output, "var heapLength uint64")
		fmt.Fprintln(output, "var err error")
	}
	for _, field := range fields {
		if field.kind == "dynamic-bytes" || field.kind == "dynamic-string" {
			fmt.Fprintf(output, "heapLength, err = syllab.AddWhole(heapLength, uint64(len(%s.%s))); if err != nil { return 0, err }\n", req.ReceiverName, field.name)
		}
	}
	fmt.Fprintln(output, "return heapLength, nil")
	fmt.Fprintln(output, "}")
	fmt.Fprintln(output)
	fmt.Fprintf(output, "func (%s *%s) Get__SerializationLength() (uint64, error) {\n", req.ReceiverName, req.TypeName)
	fmt.Fprintf(output, "heapLength, err := %s.Get__Syllab_Heap_Length(); if err != nil { return 0, err }\n", req.ReceiverName)
	fmt.Fprintf(output, "return syllab.AddWhole(%s.Get__Syllab_Stack_Length(), heapLength)\n", req.ReceiverName)
	fmt.Fprintln(output, "}")
}

func fieldOrder(order string) string {
	if order == "big" {
		return "binary.BigEndian"
	}
	return "binary.LittleEndian"
}

func decodeExpression(field generatedField) string {
	switch field.kind {
	case "bool":
		return "value_" + field.name + " != 0"
	case "int8":
		return "int8(value_" + field.name + ")"
	case "uint8", "byte":
		return "uint8(value_" + field.name + ")"
	case "int16":
		return "int16(value_" + field.name + ")"
	case "uint16":
		return "uint16(value_" + field.name + ")"
	case "int32":
		return "int32(value_" + field.name + ")"
	case "uint32":
		return "uint32(value_" + field.name + ")"
	case "int64":
		return "int64(value_" + field.name + ")"
	case "uint64":
		return "uint64(value_" + field.name + ")"
	case "float32":
		return "math.Float32frombits(uint32(value_" + field.name + "))"
	case "float64":
		return "math.Float64frombits(value_" + field.name + ")"
	default:
		return field.typeName + "(value_" + field.name + ")"
	}
}

func encodeExpression(value string, field generatedField) string {
	switch field.kind {
	case "int8":
		return "uint64(uint8(" + value + "))"
	case "int16":
		return "uint64(uint16(" + value + "))"
	case "int32":
		return "uint64(uint32(" + value + "))"
	case "int64":
		return "uint64(" + value + ")"
	case "float32":
		return "uint64(math.Float32bits(" + value + "))"
	case "float64":
		return "math.Float64bits(" + value + ")"
	default:
		return "uint64(" + value + ")"
	}
}
