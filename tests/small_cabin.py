"""Walk through a newly assembled Small Cabin on an isolated save."""
import json
from pathlib import Path
import runpy
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PLAY = ROOT / "tools/play"


def main():
    steps = ["site:3", "give:78:13", "stand:1188:-756:0", *runpy.run_path(str(PLAY))["NEW"],
             "wait:1", "b", "wait:1", "click:446,54", "wait:0.6", "click:730,505",
             'until:"kind": 130', "look:0,45", "wait:0.7", 'expect:"clear": true',
             "e", "wait:0.7", *(["e"] * 13), 'until:"done": 1', "shot:built",
             "look:0,-45", "hold:d:0.32", "hold:w:0.66", 'until:"open_doors": 1',
             "hold:w:0.44", 'until:"inside_cabin": true', "shot:inside",
             "hold:s:1.25", 'until:"open_doors": 0', 'expect:"inside_cabin": false', "shot:outside"]
    with tempfile.TemporaryDirectory() as out:
        result = subprocess.run([PLAY, "run", "--out", out, *steps], cwd=ROOT,
                                stdout=subprocess.PIPE, text=True)
        report = json.loads(result.stdout)
        assert report["ok"], report.get("error")
        built, inside, outside = [s["state"]["building"] for s in report["steps"] if s["step"].startswith("shot:")]
        assert built["given"] == 13 and inside["shelter"] and outside["done"] == 1


if __name__ == "__main__":
    main()
