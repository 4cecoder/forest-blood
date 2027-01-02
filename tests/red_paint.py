"""Exercise the village bucket using a private save in the supported level."""
import json
from pathlib import Path
import runpy
import subprocess
import tempfile

PLAY = Path(__file__).resolve().parents[1] / "tools/play"


def run(home, *steps):
    result = subprocess.run([str(PLAY), "run", "--saves", home, "--out", home, *steps],
                            text=True, capture_output=True, timeout=150)
    report = json.loads(result.stdout)
    assert report["ok"], (report.get("failed_step"), report.get("error"))
    return {s["step"]: s["state"]["things"] for s in report["steps"] if "shot" in s}


def main():
    with tempfile.TemporaryDirectory() as home:
        run(home, "site:3", *runpy.run_path(str(PLAY))["NEW"], "wait:1", "c",
            "until:SLOT 1", "Return", "until:world", "wait:1")
        path = Path(home) / "forest-blood/solo-1.json"
        save = json.loads(path.read_text())
        eye = json.loads(save["checkpoint"])
        eye.update(x=-827.53455, y=112.67508, z=884.2763, yaw=3.14159, pitch=-0.63)
        save["checkpoint"] = json.dumps(eye, separators=(",", ":"))
        path.write_text(json.dumps(save, separators=(",", ":")))
        states = run(home, "until:SINGLE PLAYER", "Return", "until:CONTINUE", "Down",
                     "Return", "until:SLOT 1", "wait:0.5", "Return", "until:world",
                     "wait:1", "shot:before", "e", "wait:0.7", "shot:after")
        before, after = states["shot:before"], states["shot:after"]
        assert before["buckets"] == 4 and before["paint_focus"] and not before["red_paint"]
        assert after["red_paint"] and not after["paint_focus"]
        assert (before["taken"], before["carried"]) == (after["taken"], after["carried"])


if __name__ == "__main__":
    main()
