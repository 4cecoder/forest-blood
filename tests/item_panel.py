"""Exercise the item browser with a private save and installed catalog."""
import json
import runpy
import subprocess
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
play = root / "tools/play"
with tempfile.TemporaryDirectory() as tmp:
    steps = ["site:3", *runpy.run_path(str(play))["NEW"], "F9", 'until:"item_panel": true',
             "8", "0", 'until:"selected_item": 80', "shot:axe", "Return", 'until:"held": 80',
             "Tab", "Down", "wait:0.4", "shot:weapons", "Home", "Left", "Right", "7", "9",
             'until:"selected_item": 79', "Home", "3", "3", 'until:"selected_item": 33',
             "Return", 'until:"33": 1', "Escape", 'until:"item_panel": false',
             "click", 'until:"blows": 1']
    result = subprocess.run([play, "run", "--out", tmp, "--saves", tmp, *steps],
                            cwd=root, capture_output=True, text=True, timeout=180)
    trace = json.loads(result.stdout)
    assert trace["ok"], (trace.get("failed_step"), trace.get("error"))
    rows = json.loads((Path(tmp) / "forest-blood/item-report.json").read_text())
    assert len(rows) > 100
    assert any(r["id"] == 80 and r["weapon"] and r["rig"] for r in rows)
    assert all(r["rig"] for r in rows if r["weapon"]), [r for r in rows if r["weapon"] and not r["rig"]]
    assert any(r["id"] == 306 and r["rig"] and r["clips"] for r in rows)
    assert any("I102" in r["issues"] for r in rows)
    shots = {s["step"]: s["state"] for s in trace["steps"] if "shot" in s}
    assert shots["shot:axe"]["wood"]["held"] != 80
    assert shots["shot:weapons"]["selected_item"] != 80
    print(len(rows), "items,", sum(r["weapon"] for r in rows), "weapon bindings")
