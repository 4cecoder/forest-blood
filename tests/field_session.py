"""Private installed-game sessions for multi-step gameplay checks."""

import math
import runpy
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

root = Path(__file__).resolve().parents[1]
play = runpy.run_path(str(root / "tools/play"))


class FieldGame(play["Game"]):
    def steps(self, *sequence):
        for command in sequence:
            self.step(command)

    def point(self, at):
        x, y, z = [a - b for a, b in zip(at, self.trace["position"])]
        yaw = (math.atan2(x, z) - self.trace["yaw"] + math.pi) % math.tau - math.pi
        pitch = math.atan2(y, math.hypot(x, z)) - self.trace["pitch"]
        dx, dy = play["PIXEL_TURN"]
        self.x(
            "mousemove_relative", "--", str(round(yaw / dx)), str(round(-pitch / dy))
        )
        time.sleep(0.35)

    def cook_and_eat(self, fire, meat, left):
        self.point(fire)
        self.steps(
            "wait:0.6",
            "shot:fire",
            "hold:e:1.1",
            "wait:0.5",
            "shot:lit",
            "r",
            "wait:0.4",
            "c",
            "wait:0.6",
            "shot:cook",
        )
        assert self.trace["building"]["meals"] == 1
        assert self.trace["bag"]["owned"].get(str(meat), 0) == left
        before = self.trace["care"]["fullness"]
        self.steps("wait:26", "shot:ready", "hold:e:1", "wait:0.8", "shot:ate")
        assert (
            self.trace["care"]["fullness"] > before
            and self.trace["building"]["meals"] == 0
        )
        print("fullness", before, self.trace["care"]["fullness"])


@contextmanager
def session(**options):
    with tempfile.TemporaryDirectory() as out:
        g = FieldGame(
            dict(
                binary=str(root / "forest-view"),
                site="3",
                out=out,
                size="",
                gl="card",
                saves="",
                install=play["STEAM"],
                level=0,
                **options,
            )
        )
        try:
            g.steps(*play["NEW"])
            yield g
        finally:
            g.close()
