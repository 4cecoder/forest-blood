"""List installed serialized clip metadata without exporting animation data."""
import argparse
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAYER = "globalgamemanagers.assets"
BINDINGS = {
    (PLAYER, 3474): "crossbow loaded", (PLAYER, 3282): "crossbow unloaded",
    (PLAYER, 3578): "crossbow fire", (PLAYER, 3389): "crossbow reload",
    (PLAYER, 3635): "axe windup", (PLAYER, 3659): "axe hit",
    (PLAYER, 3675): "axe miss", (PLAYER, 3681): "axe hit recovery",
    (PLAYER, 3684): "axe miss recovery", (PLAYER, 3326): "rabbit idle",
    (PLAYER, 3362): "rabbit travel", ("resources.assets", 2650): "deer idle",
    ("resources.assets", 2917): "deer travel", ("resources.assets", 3078): "turtle idle",
    ("resources.assets", 3127): "turtle travel",
}


def clip_name(stream, entry):
    stream.seek(entry["offset"])
    if entry["size"] < 4:
        raise ValueError("missing name length")
    size = int.from_bytes(stream.read(4), "little")
    if size > min(4096, entry["size"] - 4):
        raise ValueError("invalid name length")
    raw = stream.read(size)
    if len(raw) != size:
        raise ValueError("short name")
    return raw.decode("utf8")


for number in [2371, 2367, 2359, 2326, 2338, 2317, 2332, 2348, 2350, 2337,
               2319, 2327, 2366, 2355, 2360, 2328]:
    BINDINGS["sharedassets2.assets", number] = "flight"
for number in [3270, 3441, 3263, 3194, 3192, 3193]:
    BINDINGS[PLAYER, number] = "flight"


for number in [2330, 2339, 2343, 2369]:
    BINDINGS["sharedassets2.assets", number] = "seat cycle"
for number in [3277, 3503]:
    BINDINGS[PLAYER, number] = "carry"
for number, role in {3205: "crossbow aim", 3368: "crossbow reload", 3612: "bow draw",
                     3649: "bow aim", 3679: "bow release", 3480: "saw empty", 3458: "saw high",
                     3570: "saw low", 3574: "saw tree", 3579: "lighter ignition", 3374: "flashlight raise"}.items():
    BINDINGS[PLAYER, number] = "hand " + role

def add_hand_actions():
    source = (ROOT / "runtime/figures/strike.blood").read_text()
    table = source.split("const HAND_ACTIONS:", 1)[1].split("]", 1)[1].split("]", 1)[0]
    items = {}
    for item, idle, attack in re.findall(r"\((\d+),\s*(\d+),\s*(\d+)\)", table):
        for clip, role in ((idle, "hold"), (attack, "strike")):
            if clip != "0":
                items.setdefault((int(clip), role), []).append(item)
    for (clip, role), ids in items.items():
        BINDINGS[PLAYER, clip] = role + " " + "/".join(ids)


add_hand_actions()


def inventory(root, inspector):
    clips, avatars = [], []
    for path in sorted(root.iterdir()):
        if not (path.suffix == ".assets" or re.fullmatch(r"level\d+", path.name)):
            continue
        data = json.loads(subprocess.check_output([inspector, "inspect", path]))
        entries = [e for e in data["entries"] if e["class_id"] in (74, 90)]
        if not entries:
            continue
        motions = json.loads(subprocess.check_output([inspector, "motion-report", path]))
        by_id = {m["id"]: m for m in motions}
        with path.open("rb") as stream:
            for e in entries:
                m = by_id[e["name"]]
                key = path.name, int(e["name"])
                name = clip_name(stream, e)
                paths = set(m["paths"])
                if e["class_id"] == 90:
                    avatars.append((f"{name} ({path.name}#{key[1]})", paths))
                else:
                    clips.append((key, name, paths, m))
    for key, name, paths, m in clips:
        overlap = [(len(paths & bones), label) for label, bones in avatars]
        count = max((n for n, _ in overlap), default=0)
        candidates = [label for n, label in overlap if n == count and n > 0]
        yield (*key, name, BINDINGS.get(key, "unmapped"), m["parsed"],
               round(m["duration"], 3), len(paths), count, " | ".join(candidates))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--unity", type=Path, default=ROOT / "unity")
    args = parser.parse_args()
    rows = list(inventory(args.data, args.unity.resolve()))
    out = csv.writer(sys.stdout)
    out.writerow(["archive", "path_id", "clip", "engine_mapping", "parsed",
                  "seconds", "transform_paths", "overlap", "closest_avatars"])
    out.writerows(rows)
