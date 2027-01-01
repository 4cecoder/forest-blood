"""Exercise the smoke gates without a desktop, game files or a slow machine."""
from pathlib import Path
import runpy
import unittest
from unittest.mock import Mock, patch

play = runpy.run_path(str(Path(__file__).resolve().parents[1] / "tools/play"))


class Budgets(unittest.TestCase):
    def setUp(self):
        self.check = play["budget_errors"]
        self.result = dict(peak_mb=play["PEAK_MB"], load_ms=play["LOAD_MS"],
                           frame_ms=play["FRAME_MS"], frames=50,
                           steps=[dict(idle_cpu_percent=5, idle_limit=5)])

    def test_boundaries(self):
        self.assertEqual(self.check(self.result, True), [])
        for metric in ("peak_mb", "load_ms", "frame_ms"):
            with self.subTest(metric=metric):
                bad = dict(self.result, **{metric: self.result[metric] + 1})
                self.assertIn(metric, self.check(bad, True)[0])

    def test_idle_limits(self):
        step = self.result["steps"][0]
        step.update(idle_cpu_percent=6)
        self.assertIn("idle", self.check(self.result, True)[0])
        step.update(idle_limit=15)
        self.assertEqual(self.check(self.result, True), [])
        step.update(idle_cpu_percent=16)
        self.assertIn("idle", self.check(self.result, True)[0])

    def test_missing_world_samples(self):
        menu = dict(peak_mb=150, steps=[])
        self.assertEqual(self.check(menu, False), [])
        self.assertEqual(len(self.check(menu, True)), 2)
        self.assertTrue(self.check(dict(self.result, frames=0), True))
        self.assertTrue(self.check(dict(menu, peak_mb=0), False))

    def test_loading_counts_selection_and_first_wait_only(self):
        run = play["play"]
        game = Mock(trace={}, lines=[], start_ms=12)
        game.step.return_value = None
        game.close.return_value = (True, 0, 100)
        game.frame_stats.return_value = {}
        clock = Mock()
        clock.monotonic.side_effect = [1.0, 3.5]
        with patch.dict(run.__globals__, Game=Mock(return_value=game), seat=Mock(), time=clock):
            result = run(["Return", "until:world", "Escape", "until:world"], {})
        self.assertEqual(result["load_ms"], 2500)

    def test_frame_average_excludes_first_draw(self):
        game = play["Game"].__new__(play["Game"])
        game.frame_ns = game.frames = 0
        game.lines, game.seen = [], 0
        game.game = Mock(stderr=["FRAME_NS 500000000", "FRAME_NS 10000000",
                                 'TRACE {"world":2}', "FRAME_NS 20000000"])
        game.listen()
        self.assertEqual(game.trace, {"world": 2})
        self.assertEqual(game.lines, [])
        self.assertEqual(game.frame_stats(), {"frame_ms": 15, "frames": 2})


class LeakRounds(unittest.TestCase):
    def test_double_preserves_memory_limit(self):
        leaks = play["leaks"]
        def rising(steps, options):
            samples = [{"memory": {"own": 100 + 3 * i, "card": None}}
                       for i in range(steps.count("mem"))]
            return {"ok": True, "steps": samples}

        with patch.dict(leaks.__globals__, play=rising):
            for double in (False, True):
                report = leaks({"out": "/tmp", "double": double}, ["walking"])
                walk = report["runs"]["walking"]
                self.assertEqual(len(walk["own"]), 14 if double else 7)
                self.assertEqual(walk["may_add_mb"], 2)
                self.assertFalse(report["ok"])



if __name__ == "__main__":
    unittest.main()
