"""Forum 44684: resume a print on its own after a power blip, recipe in docs/auto-resume-after-power-loss.md.

Renders the [delayed_gcode pl_auto_resume] block cut out of the doc with Klipper's template delimiters
against virtual_sdcard status dicts, and (with U1_ROOTFS pointing at the 2.1.0 rootfs) checks the
firmware names the recipe depends on.

Not covered: a real power cut on a U1, real Klipper timers.

Run: U1_ROOTFS=<rootfs> uv run --with jinja2==3.1.4 python3 -m unittest -v tests.test_auto_resume_recipe
"""
import os
import pathlib
import re
import unittest

try:
    import jinja2
except ImportError:  # the Docker image has the firmware only
    jinja2 = None

DOC = "docs/auto-resume-after-power-loss.md"
ROOTFS = os.environ.get("U1_ROOTFS", "")
SDCARD = pathlib.Path(ROOTFS, "home/lava/klipper/klippy/extras/virtual_sdcard.py")


def _block():
    with open(DOC) as f:
        doc = f.read()
    start = doc.index("[delayed_gcode pl_auto_resume]")
    return doc[start:doc.index("```", start)]


def _render(pl_env_valid, is_active):
    env = jinja2.Environment("{%", "%}", "{", "}")  # gcode_macro.py delimiters
    tpl = _block().split("gcode:\n", 1)[1]
    sd = {"pl_env_valid": pl_env_valid, "is_active": is_active, "file_path": None, "progress": 0.0}
    out = env.from_string(tpl).render(printer={"virtual_sdcard": sd})
    return [l.strip() for l in out.splitlines() if l.strip()]


@unittest.skipIf(jinja2 is None, "needs jinja2")
class AutoResume(unittest.TestCase):
    def test_restores_after_power_loss_when_idle(self):
        self.assertIn("SDCARD_PRINT_PL_RESTORE", _render(True, False))

    def test_nothing_without_saved_state(self):
        self.assertEqual(_render(False, False), [])

    def test_nothing_while_a_print_runs(self):
        self.assertEqual(_render(True, True), [])

    def test_wait_is_inside_the_requested_range(self):
        wait = float(re.search(r"^initial_duration:\s*(\S+)", _block(), re.M).group(1))
        self.assertTrue(60 <= wait <= 1200, wait)


@unittest.skipUnless(SDCARD.is_file(), "set U1_ROOTFS to the 2.1.0 rootfs")
class FirmwareNames(unittest.TestCase):
    def setUp(self):
        self.src = SDCARD.read_text()

    def test_flag_is_in_get_status(self):
        body = self.src[self.src.index("def get_status"):self.src.index("def file_path")]
        self.assertIn("'pl_env_valid': self.pl_env_valid", body)
        self.assertIn("'is_active': self.is_active()", body)

    def test_restore_command_is_registered(self):
        self.assertIn('"SDCARD_PRINT_PL_RESTORE", self.cmd_SDCARD_PRINT_PL_RESTORE', self.src)

    def test_restore_reheats_the_bed(self):
        body = self.src[self.src.index("def restore_print"):]
        self.assertIn('run_script_from_command("M140 S{}".format(bed_temp))', body[:6000])

    def test_new_print_clears_the_saved_state(self):
        body = self.src[self.src.index("def cmd_SDCARD_PRINT_FILE("):self.src.index("def cmd_M20")]
        self.assertIn("self.rm_power_loss_info()", body)


if __name__ == "__main__":
    unittest.main()
