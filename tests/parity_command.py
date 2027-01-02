"""Exercise the headless report with a fake inspector and temporary player files."""
import base64
import copy
import json
from pathlib import Path
import struct
import subprocess
import tempfile
import unittest

PLAY = Path(__file__).resolve().parents[1] / "tools/play"
STICK, CLOTH, CLUB, FEATHER, SAP = 1, 2, 3, 4, 5


def words(*values):
    return b"".join(struct.pack("<f" if isinstance(v, float) else "<i", v) for v in values)


def workshop():
    """Made up: a stick and two cloths make a club, and a feather with sap improves it. What the game would say of both."""
    head = bytes(28) + words(0)
    book = head + words(0, 2,
                        1, 0, 0, 0, 0, CLUB, 1, 1, 2, STICK, 1, CLOTH, 2, 0, 0, 0,
                        2, 1, 0, 0, 0, CLUB, 1, 1, 3, CLUB, 1, FEATHER, 1, SAP, 1, 0, 0, 0)
    parts = head + words(1, FEATHER, 1, 0, 0, 0, 0.0, 1, 30, 0, 1, 2, 0.5, 0, 1, 0.0, 1.0, 0.0, 0.0, 2, 2, 4, 1.0, 1.0, 0.25, 0.2)

    def state(bag=(), mat=(), grown=()):
        def pile(p):
            return [dict(item=i, quantity=n) for i, n in p]
        return dict(bag=pile(bag), mat=pile(mat), marks=[], battery=20.0, grown=[dict(item=i, by=b, count=n) for i, b, n in grown])

    def turn(recipe, chosen, before, after, home):
        return dict(recipe=recipe, name="made up", before=before, chosen=chosen, times=int(chosen >= 0), closed=1000.0, after=after, home=home)
    on = [(CLUB, FEATHER, 1)]
    short = state(mat=[(STICK, 1), (CLOTH, 1)])
    return dict(
        book=base64.b64encode(book).decode(), parts=base64.b64encode(parts).decode(), seconds=[1.0, 1.0, 0.25, 0.2],
        items=[dict(id=i, name="", most=9, grows=30, holds=[], room=9) for i in range(1, 6)],
        gains=[dict(by=FEATHER, one=[0.5, 0.0], thirty=[15.0, 0.0])],
        turns=[turn(0, 0, state(mat=[(STICK, 1), (CLOTH, 3)]), state(mat=[(CLOTH, 1), (CLUB, 1)]), state(bag=[(CLOTH, 1), (CLUB, 1)])),
               turn(0, -1, short, short, state(bag=[(STICK, 1), (CLOTH, 1)])),
               turn(1, 1, state(mat=[(CLUB, 1), (FEATHER, 1), (SAP, 1)]), state(mat=[(CLUB, 1)], grown=on), state(bag=[(CLUB, 1)], grown=on))])


class Parity(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="parity ")
        self.addCleanup(tmp.cleanup)
        self.data = Path(tmp.name)
        self.inspector = self.data / "unity"
        self.inspector.write_text('#!/bin/sh\ncase "$1" in preflight) cat "$2/info";; crafting) cat "$2/crafting";; *) exit 2;; esac\n')
        self.inspector.chmod(0o755)
        self.info = dict(status="data_found", data=tmp.name, version=17, engine="5.6.5p4",
                         levels=[2], fixed_step=1/60)
        self.crafting = workshop()

    def report(self, *system, code=0):
        (self.data / "info").write_text(json.dumps(self.info))
        (self.data / "crafting").write_text(json.dumps(self.crafting))
        p = subprocess.run([PLAY, "parity", "--install", self.data, "--binary", self.inspector,
                            *system], capture_output=True, text=True, env={"PATH": "/usr/bin:/bin"})
        self.assertEqual(p.returncode, code, p.stdout + p.stderr)
        return json.loads(p.stdout)

    def test_wrong_number(self):
        self.assertEqual(self.report("physics")["systems"]["physics"]["percent"], 100)
        self.info["fixed_step"] = 0.02
        r = self.report("physics", code=1)
        self.assertEqual(list(r["systems"]), ["physics"])
        self.assertEqual(r["systems"]["physics"]["differs"][0]["installed"], 0.02)
        self.assertEqual(r["systems"]["physics"]["percent"], 0)

    def test_missing_files_and_guesses(self):
        (self.data / "level2").touch()
        r = self.report(code=1)
        self.assertTrue(r["guesses"])
        self.assertEqual(r["systems"]["format"]["percent"], 100)
        self.assertIn("level10", r["systems"]["world"]["missing"])
        self.assertIn("level2", r["systems"]["world"]["matches"])

    def test_unsupported_version_does_not_claim_world_coverage(self):
        self.info.update(status="unsupported_format", version=18)
        r = self.report(code=1)
        self.assertEqual(list(r["systems"]), ["format"])
        self.assertEqual(r["systems"]["format"]["percent"], 50)
        self.assertEqual(r["systems"]["format"]["differs"][0]["engine"], 17)

    def test_crafting(self):
        r = self.report("crafting")["systems"]["crafting"]
        self.assertEqual((r["percent"], r["recipes"]["all"], r["turns"]), (100, 2, 3))
        right = copy.deepcopy(self.crafting)

        def wrong(name, change):
            self.crafting = copy.deepcopy(right)
            change(self.crafting)
            found = self.report("crafting", code=1)["systems"]["crafting"]["differs"]
            self.assertTrue(any(name in d["name"] for d in found), (name, found))
        wrong("recipe 0", lambda c: c["turns"][0]["after"]["mat"][0].update(quantity=2))
        wrong("recipe 0", lambda c: c["turns"][0]["home"]["bag"].pop())
        wrong("recipe 0", lambda c: c["turns"][1].update(chosen=0, times=1))
        wrong("recipe 1", lambda c: c["turns"][2]["after"]["grown"].clear())
        wrong("recipe 1", lambda c: c["turns"].pop())
        wrong("recipe 0", lambda c: c["items"][CLOTH - 1].update(room=1))
        wrong("part", lambda c: c["gains"][0].update(one=[0.4, 0.0]))
        wrong("seconds", lambda c: c["seconds"].reverse())

    def test_unknown_and_failed_preflight(self):
        self.assertIn("error", self.report("unknown", code=2))
        self.info["status"] = "not_found"
        self.assertIn("not_found", self.report(code=2)["error"])


if __name__ == "__main__":
    unittest.main()
