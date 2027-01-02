"""Compare the checked-out engine's explicit assumptions with local Unity data."""
import json
import math
from pathlib import Path
import re
import struct
import subprocess

from crafting import crafting

ROOT = Path(__file__).resolve().parents[1]
SYSTEMS = ("format", "physics", "world", "crafting")


def capture(file, pattern):
    found = re.findall(pattern, (ROOT / file).read_text())
    if len(found) != 1:
        raise ValueError(f"expected one declaration in {file} for {pattern}")
    return found[0]


def guesses():
    """Keep explicitly annotated estimates out of the denominator."""
    for folder in ("src", "runtime", "rules", "viewer"):
        for path in sorted((ROOT / folder).rglob("*.blood")):
            for number, line in enumerate(path.read_text().splitlines(), 1):
                comment = line.partition("//")[2].strip("/ ")
                if re.search(r"\b(guess(?:es|ed|ing)?|estimate[ds]?|approximate(?:ly)?|ours|unverified|made up)\b", comment, re.I):
                    yield dict(file=str(path.relative_to(ROOT)), line=number, comment=comment)


def facts(system, info):
    if system == "format":
        version, prefix = capture("runtime/system/preflight.blood",
                                  r'r\.version != (\d+) \|\| !r\.engine\.starts_with\("([^"]+)"\)')
        yield "serialized_version", int(version), info.get("version")
        installed = info.get("engine")
        yield "unity_family", prefix.rstrip("."), ".".join(installed.split(".")[:2]) if installed else None
    elif system == "physics":
        step = capture("runtime/world/settling.blood", r"(?m)^const FALL_STEP:f32\s*=\s*([0-9.]+)\s*$")
        yield "wreck_settling_step_seconds", float(step), info.get("fixed_step")
    elif system == "world":
        level = capture("runtime/title/flow.blood", r"(?m)^pub const NEW_GAME_LEVEL:u64\s*=\s*(\d+)\s*$")
        yield "new_game_level_present", True, True if int(level) in info["levels"] else None
        files = capture("runtime/world/archives.blood", r"(?m)^const LEVEL_FILES:[^=]+=\s*(\[.*\])$")
        for name in json.loads(files):
            yield name, True, True if (Path(info["data"]) / name).is_file() else None


def compare(rows):
    matches, differs, missing = [], [], []
    for name, expected, installed in rows:
        if installed is None:
            missing.append(name)
        elif (math.isclose(expected, installed, rel_tol=1e-6) if isinstance(expected, float)
              else expected == installed):
            matches.append(name)
        else:
            differs.append(dict(name=name, engine=expected, installed=installed))
    total = len(matches) + len(differs) + len(missing)
    return dict(matches=matches, differs=differs, missing=missing, total=total,
                percent=round(100 * len(matches) / total, 2))


def parity(binary, install, args):
    if len(args) > 1 or (args and args[0] not in SYSTEMS):
        return dict(ok=False, fatal=True, error="choose one of " + ", ".join(SYSTEMS))
    try:
        command = [binary, "preflight"] + ([install] if install else [])
        raw = subprocess.run(command, capture_output=True, text=True, timeout=15)
        if raw.returncode:
            raise ValueError(f"inspector preflight exited {raw.returncode}")
        info = json.loads(raw.stdout)
        if info["status"] not in ("data_found", "unsupported_format", "no_levels"):
            raise ValueError("preflight: " + info["status"])
        names = args or SYSTEMS
        if info["status"] == "unsupported_format":
            names = ["format"] if not args or args == ["format"] else []
            if not names:
                raise ValueError("unsupported_format")
        systems = {name: crafting(binary, install) if name == "crafting" else compare(facts(name, info)) for name in names}
        return dict(ok=info["status"] == "data_found" and all(not (s["differs"] or s["missing"]) for s in systems.values()),
                    status=info["status"], systems=systems, guesses=list(guesses()))
    except FileNotFoundError as exc:
        return dict(ok=False, fatal=True, error=f"{exc}. Build the inspector with ./forest build inspector")
    except (OSError, ValueError, KeyError, TypeError, struct.error, subprocess.SubprocessError) as exc:
        return dict(ok=False, fatal=True, error=str(exc))
