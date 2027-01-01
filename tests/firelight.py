"""Nighttime render regression. Needs a local installation and a built viewer."""
import json
import os
from pathlib import Path
import runpy
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
play = runpy.run_path(str(ROOT / "tools/play"))


def ground(path):
    """Mean red in the patch beside the fire, away from flame, marks and HUD."""
    w, h, pixels = play["read_png"](path)
    if (w, h) != (1280, 720):
        raise ValueError("expected the default 1280 by 720 test window")
    # Each row from write_png has one initial zero filter byte.
    red = [pixels[y * (3*w+1) + 3*x + 1] for y in range(350, 460) for x in range(410, 505)]
    return sum(red) / len(red)


def portion(path):
    """Count warm red pixels on the first log, away from the central flame."""
    w, _, pixels = play["read_png"](path)
    count = 0
    for y in range(380, 448):
        for x in range(535, 609):
            i = y * (3*w+1) + 3*x + 1
            r, g, b = pixels[i:i+3]
            if r > 135 and r > 1.6*g and g > 40 and b > 20:
                count += 1
    return count


def main():
    steps = play["SMOKE"]["building"].copy()
    steps = steps[:steps.index("shot:cooking") + 1]
    steps.insert(steps.index("hold:e:0.9"), "shot:cold")
    with tempfile.TemporaryDirectory() as folder:
        result = subprocess.run([ROOT / "tools/play", "run", "--out", folder, "site:3", *steps],
                                env=dict(os.environ, FOREST_NIGHT="1"), capture_output=True, text=True)
        report = json.loads(result.stdout)
        if not report["ok"]:
            raise SystemExit(report.get("error", "building scenario failed"))
        state = report["state"]
        if not 150 < state["time"] < 210 or state["building"]["meals"] != 1:
            raise SystemExit("expected one visible meal at night")
        cold, lit = [ground(Path(folder) / name) for name in ("cold.png", "fire.png")]
        added = portion(Path(folder) / "cooking.png") - portion(Path(folder) / "fire.png")
        print(json.dumps(dict(cold=cold, lit=lit, added_meal_pixels=added)))
        if added < 150:
            raise SystemExit("the first portion did not appear beside the flame")
        if lit - cold < 5:
            raise SystemExit("the ground beside the fire did not brighten")


if __name__ == "__main__":
    main()
