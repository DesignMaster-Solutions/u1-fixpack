"""Offline replay of LayerLab's cover functions; never opens a printer connection.

Usage: python3 cover_replay.py /path/to/plugin.py /path/to/script.py
Download the original files as described in README.md. No third-party source is redistributed.
"""
import hashlib
import os
from pathlib import Path
import runpy
import sys
import tempfile

HASHES = (
    "1710152790011c77e2da40cf83b2ce6d5bc98a116548c58b6f70c1da7abb395d",
    "bf62b96d00483c3dbe0937352422674f36d1ccf85839c2311d13f523e7830699",
)
END = "SET_PURIFIER_MODE MODE=1 DESIRE_TEMP=0 FAN_SPEED=1.0 DELAY_OFF=600"
START = "SET_PURIFIER_MODE MODE=3 DESIRE_TEMP=45 FAN_SPEED=0.6 DELAY_OFF=600"
SETTINGS = {"filament_type": "ASA", "temperature_vitrification": "100",
            "filament_is_high_temperature": "0", "filament_used": "1"}


def replay(path, expected_hash):
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    assert actual == expected_hash, (path, "source changed", actual)
    module = runpy.run_path(str(path), run_name="cover_fixture")
    # Disable only logging; execute the source's unmodified cover functions.
    module["apply_cover"].__globals__["log"] = lambda message: None
    original = ["PRINT_START", START, "T0", "G1 X10 E1", END, "PRINT_END"]
    for choice in ("auto", "keep-warm", "weak", "off"):
        lines = original.copy()
        plan = module["cover_plan"](lines, SETTINGS)
        assert plan["label"] == "custom setting"
        # The pop-up builds these overrides before calling apply_cover.
        if choice == "off":
            plan["on"] = False
        elif choice != "auto":
            plan.update(mode=choice, override=True, label=choice)
        module["apply_cover"](lines, plan)
        assert (END in lines) == (choice == "auto"), (choice, lines)
        if choice == "auto":
            assert lines == original
        elif choice == "off":
            assert not any(line.startswith("SET_PURIFIER_MODE") for line in lines)
        else:
            commands = [line for line in lines if line.startswith("SET_PURIFIER_MODE")]
            assert commands == [module["PURIFIER_COMMANDS"][choice]]
        print(f"{path.name}: {choice}: end line {'kept' if END in lines else 'removed'}; PASS")


if __name__ == "__main__":
    assert len(sys.argv) == 3, __doc__
    with tempfile.TemporaryDirectory() as folder:
        os.environ["SET_AND_SEND_LOG"] = str(Path(folder) / "set-and-send.log")
        for source, digest in zip(sys.argv[1:], HASHES):
            replay(Path(source), digest)
    print("8/8 offline cover cases passed; no UI, upload or hardware test")
