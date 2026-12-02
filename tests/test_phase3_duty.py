"""PR #39: observe actual phase3 motor calls, sensor exit and neutral cleanup.

U1_FILAMENT_FEED=/path/filament_feed.py python3 -m unittest discover -s tests -p test_phase3_duty.py -v
Hardware, earlier loading phases, coil sensing and physical extrusion are not simulated.
"""
import os
import unittest
from types import SimpleNamespace

if os.environ.get("U1_PHASE3_MUTATION") == "1":
    from phase3 import run
else:
    from phase3_source import load
    run = load(os.environ["U1_FILAMENT_FEED"])


class Wheel:
    def __init__(self):
        self.count = 100

    def get_counts(self):
        return self.count


class Rig:
    def __init__(self, *, soft=False, success_retry=None, delta=2, wheel=0, fail_motor=False):
        self.calls, self.commands, self.neutral = [], [], []
        self.wheel, self.wheel_2 = [Wheel()], [Wheel()]
        self.channel_error, self.exception_code = [None], [None]
        self._feed_load_extrude_max_times = 7
        self.filament_ch = [0]
        self.check_wheel_data, self.check_coil_freq = 1, 0
        self.coil_freq_threshold_soft, self.coil_freq_threshold_hard = 800, 1500
        self.soft, self.success_retry, self.delta = soft, success_retry, delta
        self.selected_wheel, self.fail_motor = wheel, fail_motor
        self.reactor = SimpleNamespace(monotonic=lambda: 0, pause=lambda deadline: None)
        self.toolhead = SimpleNamespace(wait_moves=lambda: None, get_last_move_time=lambda: 0)
        self.motor = SimpleNamespace(run_one_cycle=self.motor_cycle)
        self.gcode = SimpleNamespace(run_script_from_command=self.command)

    def command(self, code):
        self.commands.append(code.strip())
        expected = "G1 E30 F200" if self.soft else "G1 E20 F400"
        if code.strip() == expected and len(self.calls) == self.success_retry:
            target = (self.wheel, self.wheel_2)[self.selected_wheel][0]
            target.count += self.delta

    def motor_cycle(self, direction, duty, period):
        self.calls.append((direction, duty, period))
        if self.fail_motor:
            raise RuntimeError("simulated motor failure")

    def _hang_neutral(self, channel):
        self.neutral.append(channel)


class Phase3Duty(unittest.TestCase):
    def assert_calls(self, rig, duties, periods):
        self.assertEqual(len(rig.calls), len(duties))
        for (direction, duty, period), expected_duty, expected_period in zip(rig.calls, duties, periods):
            self.assertEqual(direction, -1)
            self.assertAlmostEqual(duty, expected_duty)
            self.assertAlmostEqual(period, expected_period)

    def test_hard_filament_ramps_then_holds_and_reports_exhaustion(self):
        self.check_exhaustion(False)

    def test_soft_filament_ramps_then_holds_and_reports_exhaustion(self):
        self.check_exhaustion(True)

    def check_exhaustion(self, soft):
        rig = Rig(soft=soft)
        with self.assertRaisesRegex(ValueError, "logic error"):
            run(rig, filament_soft=soft)
        self.assert_calls(rig, [.85, .90, .95, 1, 1, 1, 1], [.1, .1, .1, .1, .1, .12, .13])
        self.assertEqual(rig.exception_code, [51])
        self.assertEqual(rig.channel_error, ["move_extrude"])
        self.assertEqual(rig.neutral, [0])
        clean = "ROUGHLY_CLEAN_NOZZLE_WITH_DISCARD"
        self.assertEqual(rig.commands.count(clean), 7)
        self.assertEqual(rig.commands.count("G1 E30 F200" if soft else "G1 E20 F400"), 21 if soft else 14)

    def test_either_encoder_stops_without_another_motor_pulse(self):
        for wheel in (0, 1):
            for soft in (False, True):
                with self.subTest(wheel=wheel, soft=soft):
                    rig = Rig(success_retry=3, wheel=wheel, soft=soft)
                    self.assertTrue(run(rig, filament_soft=soft))
                    self.assert_calls(rig, [.85, .90, .95], [.1, .1, .1])
                    self.assertEqual(rig.commands[-1], "G1 E30 F200" if soft else "G1 E20 F400")
                    self.assertEqual(rig.commands.count("ROUGHLY_CLEAN_NOZZLE_WITH_DISCARD"), 3)
                    self.assertEqual(rig.neutral, [0])
                    self.assertEqual(rig.exception_code, [None])

    def test_first_attempt_success_never_pulses_motor(self):
        rig = Rig(success_retry=0)
        self.assertTrue(run(rig))
        self.assertEqual(rig.calls, [])
        self.assertEqual(rig.commands, ["M83", "G1 E20 F400"])
        self.assertEqual(rig.neutral, [0])

    def test_encoder_one_count_waits_until_second_extrusion(self):
        rig = Rig(success_retry=3, delta=1)
        self.assertTrue(run(rig))
        self.assertEqual(rig.commands.count("G1 E20 F400"), 8)
        self.assert_calls(rig, [.85, .90, .95], [.1, .1, .1])

    def test_motor_failure_reports_error_and_returns_to_neutral(self):
        rig = Rig(fail_motor=True)
        with self.assertRaisesRegex(ValueError, "logic error"):
            run(rig)
        self.assert_calls(rig, [.85], [.1])
        self.assertEqual(rig.exception_code, [51])
        self.assertEqual(rig.channel_error, ["move_extrude"])
        self.assertEqual(rig.neutral, [0])
