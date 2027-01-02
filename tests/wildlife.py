"""Check live approaches to all three species, using only a temporary slot."""
from pathlib import Path
import json
import runpy
import subprocess
import tempfile

PLAY = Path(__file__).resolve().parents[1] / "tools/play"


def run(home, *steps):
    result = subprocess.run([str(PLAY), "run", "--saves", home, "--out", home, *steps],
                            text=True, capture_output=True, timeout=150)
    report = json.loads(result.stdout)
    assert report["ok"], (report.get("failed_step"), report.get("error"))
    return [s["state"]["wildlife"] for s in report["steps"] if "shot" in s]


def main():
    with tempfile.TemporaryDirectory() as home:
        [animals] = run(home, "site:3", *runpy.run_path(str(PLAY))["NEW"],
                        "wait:1", "shot:zones", "c", "until:SLOT 1", "Return", "until:world", "wait:1")
        assert len(animals) == 3, animals
        path = Path(home) / "forest-blood/solo-1.json"
        save = json.loads(path.read_text())
        eye = json.loads(save["checkpoint"])
        for kind, x, y, z, _ in animals:
            eye.update(x=x, y=y+4.2, z=z-10, yaw=0.0, pitch=-0.23)
            save["checkpoint"] = json.dumps(eye, separators=(",", ":"))
            path.write_text(json.dumps(save, separators=(",", ":")))
            before, after = run(home, "until:SINGLE PLAYER", "Return", "until:CONTINUE",
                                "Down", "Return", "until:SLOT 1", "wait:0.5", "Return",
                                "until:world", "wait:0.45", "shot:start", "wait:1", "shot:end")
            a, b = before[kind], after[kind]
            assert a[0] == b[0] == kind and a[4] and b[3] > a[3]+0.1, (a, b)


if __name__ == "__main__":
    main()
