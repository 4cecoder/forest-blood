"""Compare the same inventory and crossbow at one site before and after dark."""
import json
import os
from pathlib import Path
import runpy
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
play = root / "tools/play"
steps = ["site:3", *runpy.run_path(str(play))["SMOKE"]["creative"], "F9", "3", "0", "6",
         "Return", "F9", 'until:"held": 306', 'until:"model_drawn": true', "wait:1",
         "shot:crossbow", "i", 'until:"open": true', "wait:1", "shot:bag"]
brightness = []
for night in ("0", "1"):
    with tempfile.TemporaryDirectory() as tmp:
        proc = subprocess.run([play, "run", "--out", tmp, "--saves", tmp, *steps],
                              cwd=root, env=dict(os.environ, FOREST_NIGHT=night),
                              capture_output=True, text=True, timeout=180)
        result = json.loads(proc.stdout)
        assert result["ok"], (result.get("failed_step"), result.get("error"))
        shots = {s["step"]: s for s in result["steps"] if s.get("shot")}
        state = shots["shot:crossbow"]["state"]
        assert state["wood"]["action"] == 3290 and state["wood"]["model_drawn"]
        assert 306 in state["figures"]["held_models"]
        events = state["sound"]["emitters"]
        assert events, "No active sound emitters"
        if night == "1":
            assert not any(e.endswith(("/songbirds", "/open_field_day")) for e in events)
        else:
            assert not any(e.endswith(("/cricket_001", "/decidous_forest_night")) for e in events)
        brightness.append(shots["shot:bag"]["brightness"])
        print(state["time"], brightness[-1], sorted(set(events)), flush=True)
assert 5 < brightness[1] < 0.8 * brightness[0], brightness
