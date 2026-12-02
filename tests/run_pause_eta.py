#!/usr/bin/env python3
"""tools/pause_eta.py on a synthetic file and on a real Snapmaker Orca 2.4.1 U1 G-code."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import pause_eta  # noqa: E402

REAL = Path(__file__).resolve().parents[2] / "u1-dryrun/docs/sample/helado-paleta-2.4.1-lifted.gcode"


def eta(lines):
    return [l.split(" ;")[0] for l in pause_eta.add_eta(lines) if l.startswith("M117")]


def main():
    g = ["M73 P0 R30\n", "G1 X1\n", "M73 P10 R25\n", "M73 P20 R25\n", "M73 P30 R20\n", "M600\n",
         "M73 P40 R18\n", "M73 P60 R10\n", "PAUSE\n", "M73 P80 R5\n", "; M600 in a comment\n"]
    assert eta(g) == ["M117 Next pause in 10 min", "M117 Next pause in 5 min", "M117 Next pause in 0 min",
                      "M117 Next pause in 8 min", "M117 Next pause in 0 min", "M117 Last pause done"], eta(g)
    once = pause_eta.add_eta(g)
    assert pause_eta.add_eta(once) == once, "second run must add nothing"
    assert pause_eta.add_eta(["M73 P0 R9\n", "G1 X1\n"]) == ["M73 P0 R9\n", "G1 X1\n"], "no pause, no change"
    assert eta(["M600\n", "M73 P0 R9\n"]) == ["M117 Last pause done"], "pause before any M73"

    if not REAL.exists():  # the 131k-line sample lives in the sibling u1-dryrun checkout
        print("pause_eta ok: synthetic only, %s not found" % REAL)
        return
    lines = REAL.read_text().splitlines(True)
    at = next(i for i, l in enumerate(lines) if l.startswith("M73") and " R20" in l)
    lines.insert(at + 1, "M600\n")
    out = eta(lines)
    assert out[0] == "M117 Next pause in 19 min" and out[-2] == "M117 Next pause in 0 min" \
        and out[-1] == "M117 Last pause done", out
    print("pause_eta ok: real U1 file, %d M117 for a pause at R20 (%s ... %s)" % (len(out), out[0], out[-2]))


if __name__ == "__main__":
    main()
