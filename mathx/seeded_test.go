//go:build seeded

package mathx

import (
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// TestAddSeeded checks Add against every row of .data/table.json at the
// repository root. Create that file with scripts/seed-table.sh, then run
// `go test -tags seeded ./...`.
func TestAddSeeded(t *testing.T) {
	path := filepath.Join("..", ".data", "table.json")
	data, err := os.ReadFile(path)
	if err != nil {
		t.Fatalf("read %s (run scripts/seed-table.sh first): %v", path, err)
	}
	var rows []struct {
		A   int `json:"a"`
		B   int `json:"b"`
		Sum int `json:"sum"`
	}
	if err := json.Unmarshal(data, &rows); err != nil {
		t.Fatalf("parse %s: %v", path, err)
	}
	if len(rows) == 0 {
		t.Fatalf("%s has no rows", path)
	}
	for i, r := range rows {
		if got := Add(r.A, r.B); got != r.Sum {
			t.Errorf("row %d: Add(%d, %d) = %d, want %d", i, r.A, r.B, got, r.Sum)
		}
	}
}
