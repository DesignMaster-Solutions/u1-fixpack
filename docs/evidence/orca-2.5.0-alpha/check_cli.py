#!/usr/bin/env python3
"""Run four owner-visible cases on an installed Snapmaker Orca and say which are still there.

usage: check_cli.py "/Applications/Snapmaker Orca.app/Contents/MacOS/Snapmaker_Orca"
Exit 0 when all four are fixed, 1 when any is still there. Standard library only.
"""
import re, subprocess, sys, tempfile, zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(exe, out, project, *args):
    cmd = [exe, "--datadir", str(out / "data"), "--allow-newer-file", "--outputdir", str(out), *args, str(HERE / project)]
    return subprocess.run(cmd, capture_output=True, timeout=600).returncode


def filaments(path):
    """Filament of every object in an exported 3MF, then the number of painted triangles."""
    with zipfile.ZipFile(path) as z:
        config = z.read("Metadata/model_settings.config").decode()
        painted = sum(z.read(n).count(b'paint_color="') for n in z.namelist() if n.endswith(".model"))
    objects = re.split(r"<object id", config)[1:]
    return [re.search(r'key="extruder" value="(\d+)"', o).group(1) for o in objects], painted


def tower_start(lines):
    """(slicer layer, nozzle Z) where the prime tower is first printed."""
    layer, z = 0, None
    for line in lines:
        if line.startswith(";LAYER_CHANGE"):
            layer += 1
        elif line.startswith(";TYPE:Prime tower"):
            return layer, z
        elif m := re.match(r"G1 [^;]*Z([\d.]+)", line):
            z = float(m.group(1))
    return None


def main(exe):
    left = 0
    with tempfile.TemporaryDirectory() as tmp:
        for name, project in (("one color per part", "openscad_colorgroup.3mf"), ("colors inside one part", "openscad_p1_20_colors.3mf")):
            out = Path(tmp) / project
            out.mkdir()
            rc = run(exe, out, project, "--export-3mf", "out.3mf")
            used, painted = filaments(out / "out.3mf") if rc == 0 else ([], 0)
            ok = len(set(used)) > 1 or painted > 0
            left += not ok
            print(f"OpenSCAD colors, {name}: exit {rc}, filaments {used}, painted triangles {painted}: {'fixed' if ok else 'STILL THERE'}")
        out = Path(tmp) / "tower"
        out.mkdir()
        rc = run(exe, out, "no-sparse-layers-project.3mf", "--slice", "0")
        start = tower_start((out / "plate_1.gcode").read_text(errors="replace").splitlines()) if rc == 0 else None
        ok = start is not None and start[0] == 1
        left += not ok
        print(f"No sparse layers, first prime tower layer: exit {rc}, starts at layer, Z = {start}: {'fixed' if ok else 'STILL THERE'}")
        out = Path(tmp) / "plain"
        out.mkdir()
        rc = run(exe, out, "no-project-settings.3mf", "--slice", "0")
        left += rc < 0 or rc >= 128
        print(f"3MF without project settings: exit {rc}: {'STILL THERE (crash)' if rc < 0 or rc >= 128 else 'no crash'}")
    return 1 if left else 0


if __name__ == "__main__":
    assert tower_start([";LAYER_CHANGE", "G1 X1 Z.2 F1", ";TYPE:Prime tower"]) == (1, 0.2)
    assert tower_start([";LAYER_CHANGE", ";LAYER_CHANGE", "G1 Z.45", ";TYPE:Prime tower"]) == (2, 0.45)
    sys.exit(main(sys.argv[1]) if len(sys.argv) == 2 else __doc__)
