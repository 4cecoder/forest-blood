"""Compare decoded output for identical desktop installations on two hosts."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("install", type=Path)
parser.add_argument("--compare", type=Path)
parser.add_argument("--binary", type=Path)
args = parser.parse_args()
data = args.install / "TheForest_Data"
exe = args.binary.resolve() if args.binary else Path(__file__).resolve().parents[1] / "unity"


def run(*args):
    return subprocess.check_output([exe, *args])


report = {}
levels = sorted(p for p in data.glob("level*") if p.name[5:].isdigit())
if not levels:
    raise SystemExit("No numbered levels found")
for level in levels:
    output = run("world", level)
    report[level.name] = [len(json.loads(output)), hashlib.sha256(output).hexdigest()]

assets = data / "sharedassets1.assets"
checked = set()
for i, entry in enumerate(json.loads(run("inspect", assets))["entries"]):
    if entry["class_id"] != 28:
        continue
    info = json.loads(run("texture", assets, str(i)))
    fmt = info["format"]
    if fmt in checked or fmt not in (3, 4, 10, 12, 25, 27):
        continue
    if info["stream"] not in ("", assets.name + ".resS"):
        continue
    stream = [str(assets) + ".resS"] if info["stream"] else []
    pixels = run("rgba", assets, str(i), *stream)
    if len(pixels) != info["width"] * info["height"] * 4:
        raise SystemExit(f"Invalid decoded size at {i}")
    report[f"texture-{i}-format-{fmt}"] = [len(pixels), hashlib.sha256(pixels).hexdigest()]
    checked.add(fmt)
if not checked:
    raise SystemExit("No supported texture samples found")
if args.compare:
    baseline = json.loads(args.compare.read_text())
    mismatch = [k for k in sorted(report.keys() | baseline.keys()) if report.get(k) != baseline.get(k)]
    if mismatch:
        raise SystemExit("Output differs for " + ", ".join(mismatch))
print(json.dumps(report, indent=2, sort_keys=True))
