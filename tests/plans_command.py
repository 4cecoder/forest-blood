"""Exercise the check of the book's plans with a fake inspector and made-up scripts: no game is needed."""
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
PLAY = ROOT / "tools/play"
sys.path.insert(0, str(ROOT / "tools"))
import plans  # noqa: E402


def script(name, body):
    """A script's bytes: its owner, its class, its name, then `body`."""
    return b"\0" * 28 + struct.pack("<i", len(name)) + name.encode().ljust(len(name) + 3 & ~3, b"\0") + body


def structure(asks):
    """The fields of a Craft_Structure up to its ingredients. The first is made of two batches, one of three things."""
    out = b"\0" * (4 + 32 + 12 + 4) + struct.pack("<i", len(asks))
    for item, amount in asks:
        batches = struct.pack("<i", 3) + b"\1" * 36 + b"\2" * 12 + struct.pack("<i", 0) + b"\2" * 12
        out += struct.pack("<iii", item, amount, 2) + batches + struct.pack("<i", 1) + b"\3" * 24 + b"\0" * 8
    return out


class Plans(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="plans ")
        self.addCleanup(tmp.cleanup)
        self.data = Path(tmp.name)
        self.inspector = self.data / "unity"
        self.inspector.write_text('#!/bin/sh\ncase "$1" in\npreflight) cat "' + tmp.name + '/info";;\nplans) cat "$2/audit";;\n*) exit 2;;\nesac\n')
        self.inspector.chmod(0o755)
        self.info = dict(status="data_found", data=tmp.name)
        self.file = b""
        book = [60] + sorted(plans.MISSING)
        every = book + sorted({k for k, _ in plans.NUMBERS})
        self.audit = dict(book=book, swaps=[], plans=[self.plan(k) for k in every])
        self.audit["blueprints"] = self.spot("Constructions", struct.pack("<i", len(every)) + b"".join(struct.pack("<i", k).ljust(plans.BLUEPRINT, b"\0") for k in every))
        for (kind, name), fields in plans.NUMBERS.items():
            body = bytearray(120)
            for what, at, form, ours in fields:
                value = plans.constant(ours)
                if what.startswith("180-"):
                    value = 180 - value
                if isinstance(at, tuple):
                    over, under = at
                    if over is not None:
                        struct.pack_into("<" + form, body, over, value)
                    struct.pack_into("<" + form, body, under, 1 if over is not None else 1 / value)
                else:
                    struct.pack_into("<" + form, body, at, int(value) if form == "i" else value)
            self.find(kind)["scripts"].append(self.spot(name, bytes(body)))

    def spot(self, name, body):
        raw = script(name, body)
        at = len(self.file)
        self.file += raw
        return dict(name=name, file="level2", at=at, size=len(raw))

    def plan(self, kind):
        asks = [(57, 2), (34, 7)] if kind == 60 else []
        says = [dict(item=i, amount=n) for i, n in asks]
        return dict(kind=kind, ready=kind not in plans.MISSING, drawn=kind != 60, asks=says, takes=list(says), trouble="",
                    scripts=[self.spot("Craft_Structure", structure(asks))])

    def find(self, kind):
        return next(p for p in self.audit["plans"] if p["kind"] == kind)

    def report(self, code=0):
        (self.data / "info").write_text(json.dumps(self.info))
        (self.data / "audit").write_text(json.dumps(self.audit))
        (self.data / "level2").write_bytes(self.file)
        p = subprocess.run([PLAY, "plans", "--install", self.data, "--binary", self.inspector], capture_output=True, text=True, env={"PATH": "/usr/bin:/bin"})
        self.assertEqual(p.returncode, code, p.stdout + p.stderr)
        return json.loads(p.stdout)

    def faults(self):
        return {w["kind"] for w in self.report(code=1)["wrong"]}

    def test_all_well(self):
        r = self.report()
        self.assertEqual((r["in_book"], r["work"], r["wrong"]), (1 + len(plans.MISSING), 1, []))

    def test_amount_differs_from_the_installation(self):
        self.find(60)["asks"][0]["amount"] = 3
        self.assertEqual(self.faults(), {60})

    def test_takes_something_else_when_placed(self):
        self.find(60)["takes"].pop()
        self.assertEqual(self.faults(), {60})

    def test_plan_that_does_not_come_back(self):
        self.find(60)["trouble"] = "isn't the same after loading"
        r = self.report(code=1)
        self.assertEqual((r["work"], r["wrong"][0]["wrong"]), (0, "isn't the same after loading"))

    def test_lists_are_kept_up_to_date(self):
        self.find(60)["ready"] = False
        self.assertEqual(self.faults(), {60})
        self.find(60)["ready"] = True
        late = min(plans.MISSING)
        self.find(late)["ready"] = True
        self.assertEqual(self.faults(), {late})

    def test_plan_that_was_not_read(self):
        self.audit["plans"].remove(self.find(60))
        self.assertEqual(self.faults(), {60})

    def test_number_differs(self):
        at = next(s for s in self.find(84)["scripts"] if s["name"] == "DockArchitect")["at"]
        start = at + len(script("DockArchitect", b""))
        raw = bytearray(self.file)
        struct.pack_into("<f", raw, start + 48, 31.0)
        self.file = bytes(raw)
        r = self.report(code=1)
        self.assertEqual([d["name"] for d in r["numbers"]["differs"]], ["84 _maxEdgeLength"])

    def test_without_the_game_it_passes_over(self):
        self.info["status"] = "not_found"
        self.assertIn("skipped", self.report())

    def test_damaged_script_is_an_error(self):
        self.file = self.file[:100]
        self.assertIn("error", self.report(code=2))


if __name__ == "__main__":
    unittest.main()
