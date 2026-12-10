/* For license and copyright information please see the LEGAL file in the code repository */

package syllab_tests

import (
	"os"
	"path/filepath"
	"regexp"
	"runtime"
	"testing"
)

const BUDGET_SECONDS = 30

// Tier: System.
// Cost: zero child processes; reads the repository's protocol files; no file writes or clock waits.
// Process: Syllab_Lengths resolves its declared observer inclusions.
func TestSyllabLengthObserverInclusionsResolve(t *testing.T) {
	_, testFile, _, ok := runtime.Caller(0)
	if !ok {
		t.Fatal("cannot locate the observer inclusion test")
	}
	repositoryRoot := filepath.Clean(filepath.Join(filepath.Dir(testFile), "../../../../../"))
	inclusion := regexp.MustCompile(`\bin "([^"]+)"`)
	sources := []string{
		filepath.Join(repositoryRoot, "modules/computer/codec/syllab/protocol/lengths.kh"),
		filepath.Join(repositoryRoot, "modules/computer/codec/syllab/protocol/lengths.eng.kh"),
	}

	var missing []string
	for _, source := range sources {
		data, err := os.ReadFile(source)
		if err != nil {
			t.Fatalf("read %s: %v", source, err)
		}
		for _, match := range inclusion.FindAllSubmatch(data, -1) {
			target := filepath.Join(repositoryRoot, filepath.FromSlash(string(match[1])))
			if _, err := os.Stat(target); err != nil {
				missing = append(missing, filepath.Base(source)+" -> "+string(match[1]))
			}
		}
	}
	if len(missing) != 0 {
		t.Fatalf("unresolved Syllab observer inclusions: %v", missing)
	}
}
