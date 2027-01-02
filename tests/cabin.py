"""Exercise the opening mixer, seat instances and skip using an isolated save."""
import json
import os
from pathlib import Path
import runpy
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PLAY = ROOT / "tools/play"


def check_aisle(path):
    # At default FOV the closest visible passenger has dark brown hair above
    # the central seat. Blank grey upholstery passed the draw-count check.
    w, h, pixels = runpy.run_path(str(PLAY))["read_png"](path)
    seen = 0
    for y in range(int(.57*h), int(.76*h)):
        for x in range(int(.47*w), int(.56*w)):
            i = y*(3*w+1)+1+3*x
            r, g, b = pixels[i:i+3]
            seen += 6 < r < 75 and r > max(g, b)+4 and g < 30
    assert seen > w*h*.001, ("aisle passenger obscured", seen)


def main():
    new = runpy.run_path(str(PLAY))["NEW"]
    steps = [
        "site:3", "intro", *new, "wait:5", "shot:seat", "wait:0.7", "shot:steady",
        *(["look:160,0"]*4), "wait:1.2", "shot:aisle", "look:0,120", 'until:"offered": true', "e", 'until:"act": "book"',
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
        check_aisle(Path(tmp) / "aisle.png")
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
