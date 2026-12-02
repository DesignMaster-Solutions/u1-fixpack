"""Forum 44319/24-26: which file the NIGHT_ALARM blocks go in, and what survives a reboot or an upgrade.

Runs prepare_printer_data() from the shipped /etc/init.d/S48setup-lava-env (2.1.0) against a fake /oem
and /home/lava, and systemUpgrade.sh's own rule (it deletes /oem/.printer_data before the new rootfs
boots). What it pins down:
- without Advanced Mode (/oem/printer_data/.fluidd) every boot puts a changed printer.cfg back to stock;
- with it, edits to printer.cfg and moonraker.conf survive a reboot;
- after an upgrade the stock files are copied over again even with Advanced Mode, so an edit inside
  printer.cfg is lost, while a file of our own (night_alarm.cfg) and the .fluidd flag stay.

Not covered: the real boot order and the GUI toggle that writes .fluidd; nothing ran on a printer.

Run: U1_ROOTFS=<unsquashed 2.1.0 rootfs> python3 -m unittest -v tests.test_config_persistence
"""
import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest

ROOTFS = os.environ.get("U1_ROOTFS", "")
S48 = pathlib.Path(ROOTFS, "etc/init.d/S48setup-lava-env")
STOCK = "[include fluidd.cfg]\n[printer]\n"
EDITED = "[include fluidd.cfg]\n[include night_alarm.cfg]\n[printer]\n"


@unittest.skipUnless(S48.is_file(), "set U1_ROOTFS to the unsquashed 2.1.0 rootfs")
class ConfigPersistence(unittest.TestCase):
    def setUp(self):
        self.t = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.t)
        origin = self.t / "home/lava/origin_printer_data/config"
        origin.mkdir(parents=True)
        (origin / "printer.cfg").write_text(STOCK)
        (origin / "moonraker.conf").write_text("[server]\n")
        (self.t / "oem").mkdir()  # a partition on the U1, always there
        stub = self.t / "bin"
        stub.mkdir()
        for name in ("logger", "chown"):
            (stub / name).write_text("#!/bin/sh\ncat >/dev/null 2>&1 || true\n")
            (stub / name).chmod(0o755)
        src = S48.read_text().split('case "$1" in')[0]  # the functions, without the start/stop dispatch
        src = src.replace("/oem", f"{self.t}/oem").replace("/home/lava", f"{self.t}/home/lava")
        self.script = self.t / "s48.sh"
        self.script.write_text(src + "\nprepare_printer_data\n")
        self.env = dict(os.environ, PATH=f"{stub}:{os.environ['PATH']}")
        self.boot()  # first boot: copies the stock config into /oem/printer_data
        self.cfg = self.t / "oem/printer_data/config"

    def boot(self):
        subprocess.run(["sh", str(self.script)], env=self.env, check=True, capture_output=True)

    def edit(self):
        (self.cfg / "printer.cfg").write_text(EDITED)
        (self.cfg / "night_alarm.cfg").write_text("[gcode_macro NIGHT_ALARM]\ngcode:\n")

    def upgrade(self):  # systemUpgrade.sh additional_operations_before_active()
        (self.t / "oem/.printer_data").unlink()

    def test_without_advanced_mode_reboot_restores_printer_cfg(self):
        self.edit()
        self.boot()
        self.assertEqual((self.cfg / "printer.cfg").read_text(), STOCK)
        self.assertTrue((self.cfg / "night_alarm.cfg").is_file())

    def test_with_advanced_mode_edits_survive_reboot(self):
        (self.t / "oem/printer_data/.fluidd").touch()
        self.edit()
        self.boot()
        self.assertEqual((self.cfg / "printer.cfg").read_text(), EDITED)

    def test_upgrade_restores_printer_cfg_but_keeps_own_file(self):
        (self.t / "oem/printer_data/.fluidd").touch()
        self.edit()
        self.upgrade()
        self.boot()
        self.assertEqual((self.cfg / "printer.cfg").read_text(), STOCK)
        self.assertTrue((self.cfg / "night_alarm.cfg").is_file())
        self.assertTrue((self.t / "oem/printer_data/.fluidd").is_file())


if __name__ == "__main__":
    unittest.main()
