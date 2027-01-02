"""Check selected clips in a private world, including equipment changes."""
import json
from pathlib import Path
import runpy
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
play = root / "tools/play"
steps = ["site:3", *runpy.run_path(str(play))["SMOKE"]["creative"]]
for item, idle, strike in [(57, 3407, 3633), (53, 3532, 3614), (56, 3502, 3594),
                           (141, 3575, 3239), (261, 3545, 3537), (79, 3529, None)]:
    steps += ["F9", *str(item), "Return", "F9", f'until:"action": {idle}', f"shot:held{item}"]
    if item == 261:
        steps += ["down:1", f'until:"action": {strike}', f"shot:swing{item}", "up:1", f'until:"action": {idle}']
    elif strike:
        steps += ["click", f'until:"action": {strike}', f"shot:swing{item}", f'until:"action": {idle}']
with tempfile.TemporaryDirectory() as tmp:
    result = subprocess.run([play, "run", "--out", tmp, "--saves", tmp, *steps], cwd=root,
                            capture_output=True, text=True, timeout=200)
    trace = json.loads(result.stdout)
    assert trace["ok"], (trace.get("failed_step"), trace.get("error"), str(trace.get("log"))[-320:])
    for step in trace["steps"]:
        if step.get("shot"):
            state = step["state"]
            assert state["wood"]["model_drawn"], step["step"]
            assert state["wood"]["action"] in state["figures"]["hand_actions"]
            print(step["step"], state["wood"]["action"])
