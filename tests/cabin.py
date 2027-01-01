"""Exercise the opening mixer, seat instances and skip using an isolated save."""
import json
import os
from pathlib import Path
import runpy
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PLAY = ROOT / "tools/play"


def main():
    new = runpy.run_path(str(PLAY))["NEW"]
    steps = [
        "site:3", "intro", *new, "wait:5", "shot:seat", "wait:0.7", "shot:steady",
        "look:200,120", 'until:"offered": true', "e", 'until:"act": "book"',
        "wait:0.7", "shot:reading", "space", 'until:"act": "skipped"',
        "wait:0.45", "shot:skip", 'until:"scene": null', "wait:1.5", "shot:awake",
    ]
    with tempfile.TemporaryDirectory() as tmp:
        run = subprocess.run(
            [str(PLAY), "run", "--out", tmp, *steps], text=True, capture_output=True,
            timeout=130, env=dict(os.environ, FOREST_SOUND="off"),
        )
        report = json.loads(run.stdout)
        assert report["ok"], (report.get("failed_step"), report.get("error"), report.get("log"))
        states = {Path(s["shot"]).stem: s["state"] for s in report["steps"] if "shot" in s}
        seat = states["seat"]
        sources = {(link["archive"], link["owner"]) for link in seat["figures"]["links"]
                   if link["role"] == "passenger"}
        assert seat["passenger_draws"] == len(sources) > 0, (seat["passenger_draws"], sources)
        sounds = {name: state["sound"] for name, state in states.items()}
        for name in ("seat", "steady", "reading", "skip"):
            assert sounds[name]["places"] == 0 and sounds[name]["steps"] == 0, sounds
        assert sounds["seat"]["cue"] == "Cabin" and sounds["seat"]["voices"] > 0, sounds
        assert max(sounds["seat"]["peak"], sounds["steady"]["peak"]) > 0, sounds
        assert sounds["reading"]["cue"] == "CabinBook", sounds
        assert sounds["skip"]["voices"] == 0, sounds
        assert sounds["awake"]["places"] > 0, sounds
        print(sounds)


if __name__ == "__main__":
    main()
