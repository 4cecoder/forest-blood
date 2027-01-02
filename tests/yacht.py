"""Walk from the stern to the open bedroom without crouching or swimming."""
import json
from pathlib import Path
import runpy
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PLAY = ROOT / "tools/play"


def main():
    with tempfile.TemporaryDirectory() as out:
        steps = ["site:3", "stand:454:1310:78.5:50", *runpy.run_path(str(PLAY))["NEW"],
                 "wait:1", "shot:stern", "hold:w:1.6", "shot:stairs",
                 "hold:w:0.75", "shot:table", "hold:w:1.25", "shot:bedroom"]
        run = subprocess.run([PLAY, "run", "--out", out, *steps], cwd=ROOT,
                             stdout=subprocess.PIPE, text=True)
        report = json.loads(run.stdout)
        assert report["ok"], report.get("error")
        frames = [s["state"] for s in report["steps"] if s["step"].startswith("shot:")]
        assert len(frames) == 4
        for frame in frames:
            assert not frame["body"]["swims"], frame["position"]
        x, y, z = frames[-1]["position"]
        assert 473 < x < 484 and 42 < y < 45 and 1312 < z < 1319, (x, y, z)


if __name__ == "__main__":
    main()
