"""Reproduce PR #39 red/green and prepare a narrowly scoped mutmut campaign.

python3 tests/prove_phase3.py /tmp/phase3-proof
cd /tmp/phase3-proof/mutation
U1_PHASE3_MUTATION=1 mutmut run --max-children 2
U1_PHASE3_MUTATION=1 mutmut results --all true
"""
import ast
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import os
from urllib.request import urlopen

from phase3_source import extract

REFS = {
    "stock": "7ac453b50fe6779b2ec0b759038a17da5e6d671d",
    "fixed": "04ff73b5698b30372b5e5e1c1cc50f3f99ea13df",
}


def main():
    destination = Path(sys.argv[1]).resolve()
    destination.mkdir(parents=True, exist_ok=False)
    tests = Path(__file__).resolve().parent
    manifest = {}
    for label, ref in REFS.items():
        source = destination / f"filament_feed-{label}.py"
        url = f"https://raw.githubusercontent.com/DesignMaster-Solutions/u1-klipper/{ref}/klippy/extras/filament_feed.py"
        with urlopen(url, timeout=30) as response:
            source.write_bytes(response.read())
        env = dict(os.environ, U1_FILAMENT_FEED=str(source))
        env.pop("U1_PHASE3_MUTATION", None)
        result = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(tests),
                                 "-p", "test_phase3_duty.py", "-v"], env=env,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        (destination / f"{label}.txt").write_text(result.stdout)
        print(f"{label} {ref}: rc={result.returncode}\n{result.stdout}")
        if label == "stock":
            assert result.returncode == 1 and "1.0 != 0.85" in result.stdout
        else:
            assert result.returncode == 0
        manifest[label] = dict(ref=ref, url=url, sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                               returncode=result.returncode)
    mutation = destination / "mutation"
    (mutation / "tests").mkdir(parents=True)
    extracted = extract(destination / "filament_feed-fixed.py")
    # Mutate only the duty initialization, ramp, retry boundary and motor dispatch.
    # The rest still executes, but is outside this campaign's stated scope.
    lines = []
    for line in extracted.splitlines():
        target = (line.strip().startswith("duty =") or line.strip() == "if retry < 5:"
                  or "self.motor.run_one_cycle(" in line)
        lines.append(line if target else line + "  # pragma: no mutate")
    scoped = "\n".join(lines) + "\n"
    assert ast.dump(ast.parse(scoped)) == ast.dump(ast.parse(extracted))
    (mutation / "phase3.py").write_text(scoped)
    shutil.copy2(tests / "test_phase3_duty.py", mutation / "tests/test_phase3_duty.py")
    (mutation / "pyproject.toml").write_text(
        '[tool.mutmut]\nsource_paths = ["phase3.py"]\n'
        'pytest_add_cli_args_test_selection = ["tests/"]\n')
    (destination / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"Prepared mutation campaign: {mutation}; AST matches extracted firmware")


if __name__ == "__main__":
    main()
