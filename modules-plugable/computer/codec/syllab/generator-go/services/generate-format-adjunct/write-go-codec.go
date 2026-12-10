/* For license and copyright information please see the LEGAL file in the code repository */

package generator

import (
	"bytes"
	"fmt"
	"os"
	"path/filepath"
	"strings"
)

func WriteGoSyllabCodecCompanion(sourceGoFile string, request GenerateGoSyllabMethodsRequest) (string, error) {
	if filepath.Ext(sourceGoFile) != ".go" || strings.HasSuffix(sourceGoFile, ".codec.syllab.go") {
		return "", fmt.Errorf("source must be a Go type file, not a Syllab companion")
	}
	source, err := os.ReadFile(sourceGoFile)
	if err != nil {
		return "", err
	}
	request.GoType = string(source)
	generated, err := GenerateGoSyllabMethods(request)
	if err != nil {
		return "", err
	}

	outputPath := strings.TrimSuffix(sourceGoFile, filepath.Ext(sourceGoFile)) + ".codec.syllab.go"
	existing, err := os.ReadFile(outputPath)
	if err == nil && !bytes.HasPrefix(existing, []byte(generatedFileHeader)) {
		return "", fmt.Errorf("refusing to replace unowned Syllab companion %q", outputPath)
	}
	if err != nil && !os.IsNotExist(err) {
		return "", err
	}
	if err := os.WriteFile(outputPath, []byte(generatedFileHeader+generated), 0o644); err != nil {
		return "", err
	}
	return outputPath, nil
}
