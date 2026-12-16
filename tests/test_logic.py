"""Offline self-checks for WaterApp logic. Run: python -m unittest discover tests"""
import copy
import os
import plistlib
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import autostart
import config
import reminders


def default_cfg():
    return copy.deepcopy(config.DEFAULT_CONFIG)


class TimeWindowTest(unittest.TestCase):
    def test_normal_window(self):
        self.assertFalse(reminders.in_window(8 * 60 + 59, 9 * 60, 18 * 60))
        self.assertTrue(reminders.in_window(9 * 60, 9 * 60, 18 * 60))
        self.assertTrue(reminders.in_window(12 * 60 + 59, 9 * 60, 18 * 60))
        self.assertFalse(reminders.in_window(18 * 60, 9 * 60, 18 * 60))

    def test_overnight_window(self):
        self.assertTrue(reminders.in_window(23 * 60, 22 * 60, 6 * 60))
        self.assertTrue(reminders.in_window(5 * 60 + 59, 22 * 60, 6 * 60))
        self.assertFalse(reminders.in_window(6 * 60, 22 * 60, 6 * 60))
        self.assertFalse(reminders.in_window(12 * 60, 22 * 60, 6 * 60))

    def test_equal_bounds_is_empty(self):
        self.assertFalse(reminders.in_window(10 * 60, 9 * 60, 9 * 60))

    def test_parse_hhmm(self):
        self.assertEqual(reminders.parse_hhmm("9:05"), 545)
        self.assertEqual(reminders.parse_hhmm(" 18:00 "), 1080)
        with self.assertRaises(ValueError):
            reminders.parse_hhmm("24:00")
        with self.assertRaises(ValueError):
            reminders.parse_hhmm("abc")

    def test_is_active_work_and_lunch(self):
        cfg = default_cfg()
        self.assertTrue(reminders.is_active(10 * 60, cfg))
        self.assertFalse(reminders.is_active(12 * 60 + 30, cfg))
        self.assertTrue(reminders.is_active(13 * 60 + 30, cfg))
        self.assertFalse(reminders.is_active(18 * 60, cfg))
        cfg["work"]["lunch_enabled"] = False
        self.assertTrue(reminders.is_active(12 * 60 + 30, cfg))
        cfg["work"]["enabled"] = False
        self.assertTrue(reminders.is_active(3 * 60, cfg))


class EngineTest(unittest.TestCase):
    def make(self, start=1000.0):
        return reminders.Engine(
            {"eye": 1200, "water": 1800, "stand": 3600},
            {"eye": True, "water": True, "stand": True},
            start,
        )

    def test_fires_at_interval(self):
        e = self.make()
        self.assertIsNone(e.next_fire(1000 + 1199.9, True, False))
        self.assertEqual(e.next_fire(1000 + 1200, True, False), "eye")
        self.assertEqual(e.due["eye"], 1000 + 2400)

    def test_only_one_per_tick(self):
        e = self.make()
        e.due["eye"] = 500
        e.due["water"] = 500
        self.assertEqual(e.next_fire(1000, True, False), "eye")
        self.assertEqual(e.due["water"], 500)

    def test_disabled_never_fires(self):
        e = self.make()
        e.set_enabled("eye", False, 1000)
        e.set_enabled("water", False, 1000)
        e.set_enabled("stand", False, 1000)
        self.assertIsNone(e.next_fire(1000 + 1800, True, False))
        e.set_enabled("water", True, 2000)
        self.assertEqual(e.due["water"], 2000 + 1800)
        self.assertEqual(e.next_fire(2000 + 1800, True, False), "water")

    def test_set_interval(self):
        e = self.make()
        e.set_interval("eye", 1500, 1000)
        self.assertEqual(e.due["eye"], 2500)

    def test_snooze(self):
        e = self.make()
        e.snooze("water", 1000, 600)
        self.assertEqual(e.due["water"], 1600)

    def test_inactive_rearms_when_work_resumes(self):
        e = self.make()
        e.due["eye"] = 1000 + 600
        # Due time falls inside the quiet window: re-armed from "now", not fired.
        self.assertIsNone(e.next_fire(1000 + 600, False, False))
        self.assertEqual(e.due["eye"], 1000 + 600 + 1200)
        self.assertEqual(e.next_fire(1000 + 600 + 1200, True, False), "eye")

    def test_blocked_delay(self):
        e = self.make()
        e.due["eye"] = 500
        self.assertIsNone(e.next_fire(1000, True, True))
        self.assertEqual(e.due["eye"], 1000 + 60)
        self.assertEqual(e.next_fire(1060, True, False), "eye")

    def test_pause_preserves_remaining(self):
        e = self.make()
        e.due["eye"] = 1500
        e.pause(1000, 300)
        self.assertTrue(e.is_paused(1100))
        self.assertEqual(e.pause_remaining(1100), 200)
        self.assertIsNone(e.next_fire(1300, True, False))
        self.assertEqual(e.due["eye"], 1800)
        self.assertEqual(e.next_fire(1800, True, False), "eye")

    def test_resume_early_shifts_due(self):
        e = self.make()
        e.due["eye"] = 1500
        e.pause(1000, 300)
        e.resume(1100)  # only 100s elapsed
        self.assertFalse(e.is_paused(1100))
        self.assertEqual(e.due["eye"], 1600)
        self.assertEqual(e.next_fire(1600, True, False), "eye")

    def test_auto_expiry_shifts_due(self):
        e = self.make()
        e.due["eye"] = 1500
        e.pause(1000, 300)
        self.assertIsNone(e.next_fire(1301, True, False))
        self.assertFalse(e.is_paused(1301))
        self.assertEqual(e.due["eye"], 1800)
        self.assertEqual(e.next_fire(1800, True, False), "eye")

    def test_overdue_while_paused_shifts_with_pause(self):
        e = self.make()
        e.due["eye"] = 1100
        e.pause(1000, 300)
        self.assertIsNone(e.next_fire(1100, True, False))
        self.assertEqual(e.next_fire(1400, True, False), "eye")

    def test_enable_while_paused_waits_for_pause_end(self):
        e = self.make()
        e.pause(1000, 300)
        e.set_enabled("water", False, 1100)
        e.set_enabled("water", True, 1100)
        self.assertEqual(e.due["water"], 1000 + 1800)
        self.assertEqual(e.due["water"] + 300, 1300 + 1800)


class ConfigTest(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "config.json")
            cfg = default_cfg()
            cfg["eye"]["interval_min"] = 25
            cfg["work"]["start"] = "8:30"
            config.save_config(cfg, path)
            loaded = config.load_config(path)
            self.assertEqual(loaded["eye"]["interval_min"], 25)
            self.assertEqual(loaded["work"]["start"], "08:30")

    def test_missing_file_returns_defaults(self):
        with tempfile.TemporaryDirectory() as d:
            cfg = config.load_config(os.path.join(d, "nope.json"))
            self.assertEqual(cfg, config.DEFAULT_CONFIG)

    def test_normalize_clamps_and_fixes(self):
        raw = {
            "eye": {"enabled": "x", "interval_min": 9999, "duration_sec": 0},
            "work": {"start": "bad", "end": "25:00", "lunch_enabled": False},
            "unknown": 1,
        }
        cfg = config.normalize(raw)
        self.assertTrue(cfg["eye"]["enabled"])
        self.assertEqual(cfg["eye"]["interval_min"], 240)
        self.assertEqual(cfg["eye"]["duration_sec"], 5)
        self.assertEqual(cfg["work"]["start"], "09:00")
        self.assertEqual(cfg["work"]["end"], "18:00")
        self.assertFalse(cfg["work"]["lunch_enabled"])
        self.assertNotIn("unknown", cfg)
        partial = config.normalize({"eye": {"interval_min": 15}})
        self.assertEqual(partial["eye"]["interval_min"], 15)
        self.assertEqual(partial["water"]["interval_min"], 30)
        self.assertFalse(partial["topmost"])
        self.assertTrue(config.normalize({"topmost": True})["topmost"])

    def test_corrupt_file_returns_defaults(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "config.json")
            with open(path, "w", encoding="utf-8") as f:
                f.write("{not json")
            self.assertEqual(config.load_config(path), config.DEFAULT_CONFIG)

    def test_normalize_equal_work_bounds_restored(self):
        cfg = config.normalize({"work": {"start": "09:00", "end": "09:00"}})
        self.assertEqual(cfg["work"]["start"], "09:00")
        self.assertEqual(cfg["work"]["end"], "18:00")


class AutostartTest(unittest.TestCase):
    def test_startup_command_has_minimized_flag(self):
        cmd = autostart.startup_command()
        self.assertTrue(cmd.endswith("--minimized"))

    def test_launch_agent_plist(self):
        args = ["/Applications/WaterApp.app/Contents/MacOS/WaterApp", "--minimized"]
        data = plistlib.loads(autostart.launch_agent_plist(args))
        self.assertEqual(data["Label"], autostart.LAUNCH_LABEL)
        self.assertEqual(data["ProgramArguments"], args)
        self.assertTrue(data["RunAtLoad"])
        self.assertEqual(data["LimitLoadToSessionType"], "Aqua")

    def test_launch_agent_path(self):
        path = autostart.launch_agent_path()
        self.assertEqual(path.parts[-3:], ("Library", "LaunchAgents", f"{autostart.LAUNCH_LABEL}.plist"))


if __name__ == "__main__":
    unittest.main()
