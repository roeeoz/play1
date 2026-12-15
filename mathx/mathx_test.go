package mathx

import "testing"

func TestAdd(t *testing.T) {
	if got := Add(2, 3); got != 5 {
		t.Fatalf("Add(2, 3) = %d, want 5", got)
	}
}

func TestNeg(t *testing.T) {
	for _, c := range []struct{ in, want int }{{3, -3}, {-4, 4}, {0, 0}} {
		if got := Neg(c.in); got != c.want {
			t.Fatalf("Neg(%d) = %d, want %d", c.in, got, c.want)
		}
	}
}
