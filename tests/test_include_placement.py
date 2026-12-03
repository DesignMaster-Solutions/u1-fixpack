"""Forum 44319/39: where the [include night_alarm.cfg] line may go in the U1's printer.cfg.

The stock 2.1.0 printer.cfg (and printer_v2.cfg) ends with Klipper's SAVE_CONFIG block, holding
[bed_mesh default]. This feeds the shipped file, with the include added at the top or at the very end,
to _find_autosave_data() from the 2.1.0 klippy/configfile.py and checks what Klipper keeps:
- under [include fluidd.cfg]: the SAVE_CONFIG block is still read (bed_mesh default loads);
- appended after the block: Klipper logs "modifications after header" and drops the whole block.

Run: U1_ROOTFS=<unsquashed 2.1.0 rootfs> python3 -m unittest -v tests.test_include_placement
"""
import importlib.util
import os
import pathlib
import sys
import unittest

ROOTFS = os.environ.get("U1_ROOTFS", "")
CONFIGFILE = pathlib.Path(ROOTFS, "home/lava/klipper/klippy/configfile.py")
CFG_DIR = pathlib.Path(ROOTFS, "home/lava/origin_printer_data/config")
LINE = "[include night_alarm.cfg]"


def find_autosave(data):
    if str(CONFIGFILE.parent) not in sys.path:
        sys.path.insert(0, str(CONFIGFILE.parent))  # configfile.py imports coded_exception from klippy/
    spec = importlib.util.spec_from_file_location("u1_configfile", CONFIGFILE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.PrinterConfig._find_autosave_data(None, data)


@unittest.skipUnless(CONFIGFILE.is_file(), "set U1_ROOTFS to the unsquashed 2.1.0 rootfs")
class IncludePlacement(unittest.TestCase):
    def check(self, name):
        stock = (CFG_DIR / name).read_text()
        self.assertTrue(stock.startswith("[include fluidd.cfg]\n"))
        _, autosave = find_autosave(stock)
        self.assertIn("[bed_mesh default]", autosave)

        top = stock.replace("[include fluidd.cfg]\n", "[include fluidd.cfg]\n" + LINE + "\n", 1)
        regular, autosave = find_autosave(top)
        self.assertIn(LINE, regular)
        self.assertIn("[bed_mesh default]", autosave)

        end = stock.rstrip("\n") + "\n" + LINE + "\n"
        with self.assertLogs(level="WARNING") as log:
            _, autosave = find_autosave(end)
        self.assertEqual(autosave, "")
        self.assertIn("modifications after header", log.output[0])

    def test_printer_cfg(self):
        self.check("printer.cfg")

    def test_printer_v2_cfg(self):
        self.check("printer_v2.cfg")


if __name__ == "__main__":
    unittest.main()
