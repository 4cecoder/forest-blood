"""Try every plan of the survival book without a window, and compare it with the installation's own bytes.

The inspector (./unity plans) reads the plans as the game does, puts one of each down, fills it, saves it and loads it back.
This reads the same scripts again by itself: what each plan asks for, and the numbers that its drawing goes by.
"""
import json
import math
from pathlib import Path
import re
import struct
import subprocess

ROOT = Path(__file__).resolve().parents[1]

# Plans of the book that can't be placed yet, and why. One that can be placed has to leave this list.
MISSING = {
    93: "coaster: drawn from point to point (#9)",
    3002: "zipline: drawn between two places, and its rope is counted by its length (#9)",
}
# Plans that can be placed, filled and kept, but lack something that the original has.
PARTLY = {
    **dict.fromkeys((165, 251, 260, 340, 3003), "belongs on a tree (#22)"),
    **dict.fromkeys((120, 370, 9000, 9005), "its legs, and the logs for them (#22)"),
    5020: "its legs, and standing on cliffs (#22)",
    205: "hangs from nothing yet (#22)",
    88: "doesn't float (#25)",
    150: "can't be pushed, and its finished model isn't read (#25)",
    91: "nothing can be planted in it (#55)",
    87: "only cuts floors and roofs; the original also breaks what else is in the way (#25)",
    281: "makes its wall no stronger (#25)",
    162: "stays when a building it's tied to goes (#25)",
}


def constant(name, text=None):
    """A number that the engine's building rules declare."""
    if text is None:
        text = "\n".join(p.read_text() for p in sorted((ROOT / "rules/building").glob("*.blood")))
    found = re.findall(rf"(?m)^(?:pub )?const {name}:\w+ = (-?[\d.]+)\s*(?:$|//)", text)
    if len(found) != 1:
        raise ValueError(f"expected one number called {name} in rules/building")
    return float(found[0])


# Kind -> script -> what a number is: where it lies after the script's name and how it's kept, and what the engine has.
# The places follow the order of the fields in the game's own type trees.
WALLS = [("_closureSnappingDistance", 64, "f", "RING_SNAP"), ("_maxPoints", 72, "i", "WALL_POINTS"), ("_minAngleBetweenEdges", 76, "f", "WALL_ANGLE")]
NUMBERS = {
    (271, "WallArchitect"): WALLS + [("_maxHeight", 88, "f", "WALL_TALL")],
    (280, "WallDefensiveArchitect"): WALLS,
    (272, "StickFenceArchitect"): WALLS + [("_spread", 92, "i", "SPREAD")],
    (274, "BoneFenceArchitect"): WALLS + [("_spread", 92, "i", "SPREAD")],
    (273, "RockFenceArchitect"): WALLS + [("_offset", 92, "f", "ROCK")],
    (350, "RockPathArchitect"): WALLS[:2] + [("_minAngleBetweenEdges", 76, "f", "PATH_ANGLE"), ("_maxSegmentHorizontalScale", 68, "f", "PATH_LONGEST"),
                                 ("_width", 92, "i", "PATH_HALF"), ("_minRockCount", 96, "i", "PATH_NEAREST")],
    (85, "FoundationArchitect"): [("_closureSnappingDistance", 40, "f", "RING_SNAP"), ("_maxLogScale/_maxScaleLogCost", (44, 48), "f", "LOG_MAKES"),
                                 ("_minAngleBetweenEdges", 52, "f", "FOUNDATION_ANGLE"), ("_maxPoints", 56, "i", "FOUNDATION_POINTS"),
                                 ("_maxHeightPercentWithoutDiagonal", 60, "f", "LEANS_FROM"), ("_logItemId", 80, "i", "LOG")],
    (82, "FloorArchitect"): [("_anchorCastRadius", 12, "f", "CASTER_RADIUS"), ("_maxLogScale/_maxScaleLogCost", (64, 68), "f", "FLOOR_MAKES"), ("_logItemId", 96, "i", "LOG")],
    (81, "RoofArchitect"): [("_maxLogScale/_maxScaleLogCost", (56, 60), "f", "ROOF_MAKES"), ("_minHeight", 72, "f", "ROOF_LEAST"), ("_logItemId", 92, "i", "LOG")],
    (83, "StairsArchitect2"): [("_maxEdgeLength", 48, "f", "FLIGHT_MOST"), ("_logItemId", 84, "i", "LOG")],
    (91, "GardenArchitect"): [("_maxSize", 44, "f", "BED_MOST"), ("_maxLogScale/_maxScaleLogCost", (48, 52), "f", "BED_STRETCH"), ("_logItemId", 80, "i", "LOG")],
    (84, "DockArchitect"): [("_maxEdgeLength", 48, "f", "DOCK_EDGE"), ("1/_logCost", (None, 56), "f", "DOCK_MAKES"), ("180-_maxAngleBetweenEdges", 60, "f", "DOCK_ANGLE"),
                           ("groundToWaterMaxDistance", 64, "f", "DOCK_SHORE"), ("_maxPoints", 68, "i", "DOCK_POINTS"), ("_logItemId", 92, "i", "LOG")],
    (162, "BridgeArchitect"): [("_castDistanceRatio", 12, "f", "HOOK_REACH"), ("_verticalBend", 52, "f", "BRIDGE_BEND"), ("_maxColliderLength", 56, "f", "BRIDGE_SOLID"), ("_logItemId", 76, "i", "LOG")],
    (281, "WallDefensiveChunkReinforcement"): [("_castDistanceRatio", 12, "f", "BRACE_REACH"), ("_stickCostPerLog", 52, "i", "BRACE_STICKS"), ("_rockCostPerLog", 60, "i", "BRACE_ROCKS")],
}


class Bytes:
    """Reads a script as Unity keeps it: little-endian, after its owner, its class and its name."""

    def __init__(self, data, spot):
        with open(Path(data) / spot["file"], "rb") as f:
            f.seek(spot["at"])
            self.raw = f.read(spot["size"])
        self.at = 28
        size = self.number()
        self.at += size + 3 & ~3
        self.start = self.at

    def number(self):
        value, = struct.unpack_from("<i", self.raw, self.at)
        self.at += 4
        return value

    def field(self, at, kind):
        return struct.unpack_from("<" + kind, self.raw, self.start + at)[0]

    def count(self):
        n = self.number()
        if not 0 <= n <= 20000:
            raise ValueError("a list of impossible length")
        return n


LINK = 12  # bytes of a reference: a file and an object
BLUEPRINT = 136


def asked(data, spot):
    """Item and amount of each ingredient in a Craft_Structure."""
    b = Bytes(data, spot)
    b.at += 4 + 32 + LINK + 4
    out = []
    for _ in range(b.count()):
        item, amount = b.number(), b.number()
        for _ in range(b.count() + 1):  # the last is an older way to say the same
            things = b.count()
            b.at += LINK * things + LINK
        b.at += 8
        out.append((item, amount))
    return out


def listed(data, spot):
    """The kinds in the level's list of blueprints."""
    b = Bytes(data, spot)
    return [struct.unpack_from("<i", b.raw, b.at + k * BLUEPRINT)[0] for k in range(b.count())]


def numbers(data, plans):
    for (kind, script), fields in NUMBERS.items():
        spot = next((s for s in plans[kind]["scripts"] if s["name"] == script), None) if kind in plans else None
        b = Bytes(data, spot) if spot else None
        for name, at, form, ours in fields:
            value = None
            if b:
                if isinstance(at, tuple):
                    value = (b.field(at[0], form) if at[0] is not None else 1) / b.field(at[1], form)
                else:
                    value = b.field(at, form)
                if name.startswith("180-"):
                    value = 180 - value
            yield f"{kind} {name}", constant(ours), value


def pairs(asks):
    return [(a["item"], a["amount"]) for a in asks]


def judge(data, audit):
    plans = {p["kind"]: p for p in audit["plans"]}
    swaps = {s[0]: s[1:] for s in audit["swaps"]}
    wrong = []

    def fault(kind, what):
        wrong.append({"kind": kind, "wrong": what})
    for kind in sorted(set(listed(data, audit["blueprints"])) ^ set(plans)):
        fault(kind, "the engine and the level's list of blueprints don't agree that it exists")
    for kind in sorted(set(MISSING) - set(audit["book"])):
        fault(kind, "on the list of missing plans, but not in the book")
    well = []
    for kind in audit["book"]:
        before = len(wrong)
        p = plans.get(kind)
        if p is None:
            fault(kind, "in the book, but not read")
        elif kind in MISSING:
            if p["ready"]:
                fault(kind, "can be placed: take it off the list of missing plans")
            continue
        elif not p["ready"]:
            fault(kind, "can't be placed, and isn't on the list of missing plans")
        for side in swaps.get(kind, ()):
            if not plans.get(side, {}).get("ready"):
                fault(kind, f"becomes {side}, which can't be placed")
        if len(wrong) == before:
            well.append(kind)
    sides = {s for both in swaps.values() for s in both}
    for kind, p in plans.items():
        scripts = [s for s in p["scripts"] if s["name"] == "Craft_Structure"]
        own = asked(data, scripts[0]) if scripts else []
        if own != pairs(p["asks"]):
            fault(kind, f"asks for {pairs(p['asks'])}; the installation says {own}")
        if not p["ready"] or kind in swaps:
            continue
        if p["trouble"]:
            fault(kind, p["trouble"])
        if not p["drawn"] and pairs(p["takes"]) != own:
            fault(kind, f"takes {pairs(p['takes'])}; the installation says {own}")
    bad = {w["kind"] for w in wrong}
    same, differs = 0, []
    for name, ours, installed in numbers(data, plans):
        if installed is not None and math.isclose(ours, installed, rel_tol=1e-4):
            same += 1
        else:
            differs.append(dict(name=name, engine=ours, installed=installed))
    return dict(ok=not wrong and not differs, in_book=len(audit["book"]), work=len([k for k in well if k not in bad]), blueprints=len(plans),
                drawn=sorted(k for k, p in plans.items() if p["drawn"] and p["ready"] and k not in swaps),
                missing={str(k): why for k, why in MISSING.items()}, partly={str(k): why for k, why in sorted(PARTLY.items())},
                not_in_book=sorted(set(plans) - set(audit["book"]) - sides), wrong=wrong, numbers=dict(same=same, differs=differs))


def plans(binary, install):
    def ask(*args):
        r = subprocess.run([binary, *args], capture_output=True, text=True, timeout=120)
        if r.returncode:
            raise ValueError(f"inspector {args[0]} exited {r.returncode}: {r.stderr.strip()[-400:]}")
        return json.loads(r.stdout)
    try:
        info = ask("preflight", *([install] if install else []))
        if info["status"] == "not_found":
            return dict(ok=True, skipped="the game isn't installed here")
        if info["status"] != "data_found":
            raise ValueError("preflight: " + info["status"])
        return judge(info["data"], ask("plans", info["data"]))
    except FileNotFoundError as exc:
        return dict(ok=False, fatal=True, error=f"{exc}. Build the inspector with ./forest build inspector")
    except (OSError, ValueError, KeyError, TypeError, struct.error, subprocess.SubprocessError) as exc:
        return dict(ok=False, fatal=True, error=f"{type(exc).__name__}: {exc}")
