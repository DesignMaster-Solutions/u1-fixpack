"""Compile the real color helper from pinned Orca sources, without the GUI linker.

python3 tests/prove_orca_thumbnail.py /tmp/orca-color-proof [--mutate]
Requires a C++17 compiler; --mutate additionally requires universalmutator (mutate).
This does not render pixels, execute GLVolume/LOD, or test a printer screen.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from urllib.request import urlopen

REFS = {
    "stock": "5e55489d183760c465c1fa114989c421c64e9b6c",
    "fixed": "22ea9a9a38c7d452ff1e2156fa76e5af0d9e13b3",
}
PATHS = ["src/libslic3r/Color.hpp", "src/libslic3r/Color.cpp",
         "src/slic3r/GUI/3DScene.cpp", "src/slic3r/GUI/GLCanvas3D.cpp"]


def only(pattern, source):
    matches = re.findall(pattern, source, re.S)
    if len(matches) != 1:
        raise ValueError(f"Expected exactly one source block for {pattern!r}, got {len(matches)}")
    return matches[0]


def extract(sources, label):
    constructor = only(r"(ColorRGBA::ColorRGBA\(float r, float g, float b, float a\).*?\n\{\n\})",
                       sources[PATHS[1]])
    helper = only(r"(float FullyTransparentMaterialThreshold.*?)(?=\nnamespace Slic3r \{)",
                  sources[PATHS[2]])
    call = only(r"(ColorRGBA new_color = adjust_color_for_rendering\(curr_color(?:, black_floor)?\);)",
                sources[PATHS[3]])
    if label == "stock":
        wrapper = call
    else:
        selector = only(r"(const float black_floor = .*?;)\n", sources[PATHS[3]])
        wrapper = "struct { bool gcode_thumbnail; } thumbnail_params{gcode};\n" + selector + "\n" + call
    return ('#include "Color.hpp"\nnamespace Slic3r {\n' + constructor + '\n}\n' + helper
            + '\nSlic3r::ColorRGBA render(const Slic3r::ColorRGBA& color, bool gcode, bool ban_light) {\n'
            + 'using Slic3r::ColorRGBA;\nconst ColorRGBA& curr_color = color;\n'
            + wrapper + '\nreturn new_color;\n}\n')


def execute(folder, label, compiler):
    build = subprocess.run([compiler, "-std=c++17", "-O0", "test.cpp", "-o", "test"],
                           cwd=folder, capture_output=True, text=True, timeout=40)
    if build.returncode:
        (folder / f"{label}-compile.txt").write_text(build.stdout + build.stderr)
        return "invalid"
    run = subprocess.run([str(folder / "test")], cwd=folder, capture_output=True, text=True, timeout=5)
    (folder / f"{label}.txt").write_text(run.stdout + run.stderr)
    if run.returncode not in (0, 1):
        raise RuntimeError(f"Unexpected runtime failure {label}: {run.returncode}")
    return "passed" if run.returncode == 0 else "failed"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--mutate", action="store_true")
    args = parser.parse_args()
    dest = args.destination.resolve()
    dest.mkdir(parents=True, exist_ok=False)
    compiler = os.environ.get("CXX", "c++")
    manifest = {"compiler": subprocess.check_output([compiler, "--version"], text=True).splitlines()[0],
                "sources": {}, "results": {}}
    for label, ref in REFS.items():
        folder = dest / label
        folder.mkdir()
        sources = {}
        manifest["sources"][label] = {}
        for path in PATHS:
            url = f"https://raw.githubusercontent.com/DesignMaster-Solutions/OrcaSlicer/{ref}/{path}"
            with urlopen(url, timeout=30) as response:
                data = response.read()
            sources[path] = data.decode()
            (folder / Path(path).name).write_bytes(data)
            manifest["sources"][label][path] = {"url": url, "sha256": hashlib.sha256(data).hexdigest()}
        (folder / "subject.cpp").write_text(extract(sources, label))
        shutil.copyfile(Path(__file__).with_name("orca_thumbnail_color.cpp"), folder / "test.cpp")
        result = execute(folder, label, compiler)
        manifest["results"][label] = result
        print(f"{label} {ref}: {result}", flush=True)
        if result == "invalid":
            raise RuntimeError((folder / f"{label}-compile.txt").read_text())
        print((folder / f"{label}.txt").read_text(), end="", flush=True)
        if result != ("failed" if label == "stock" else "passed"):
            raise RuntimeError(f"Unexpected {label} result: {result}")
    if args.mutate:
        folder = dest / "fixed"
        original = (folder / "subject.cpp").read_bytes()
        # Mutate only production helper/constants/selector, not ColorRGBA or test adapters.
        lines = (folder / "subject.cpp").read_text().splitlines()
        start = next(i for i, line in enumerate(lines, 1) if line.startswith("float FullyTransparent"))
        end = next(i for i, line in enumerate(lines, 1) if line.startswith("Slic3r::ColorRGBA render("))
        scope = list(range(start, end)) + [i for i, line in enumerate(lines, 1) if "const float black_floor =" in line]
        (folder / "lines.txt").write_text("\n".join(map(str, scope)) + "\n")
        (folder / "mutants").mkdir()
        gen = subprocess.run(["mutate", "subject.cpp", "--noCheck", "--lines", "lines.txt",
                              "--mutantDir", "mutants"], cwd=folder, capture_output=True, text=True, timeout=60)
        (folder / "generation.txt").write_text(gen.stdout + gen.stderr)
        gen.check_returncode()
        counts = {"invalid": 0, "failed": 0, "passed": 0}
        survivors = []
        try:
            mutants = sorted((folder / "mutants").glob("*.cpp"))
            if not mutants:
                raise RuntimeError("No C++ mutants generated")
            for mutant in mutants:
                (folder / "subject.cpp").write_bytes(mutant.read_bytes())
                result = execute(folder, mutant.stem, compiler)
                counts[result] += 1
                if result == "passed":
                    survivors.append(mutant.name)
            print(f"mutation: {counts}; survivors: {survivors}", flush=True)
            manifest["mutation"] = {"counts": counts, "survivors": survivors}
        finally:
            (folder / "subject.cpp").write_bytes(original)
        if execute(folder, "restored", compiler) != "passed":
            raise RuntimeError("Restored baseline did not pass")
    (dest / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main()
