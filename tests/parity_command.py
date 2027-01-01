"""Exercise the headless report with a fake inspector and temporary player files."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

PLAY = Path(__file__).resolve().parents[1] / "tools/play"


class Parity(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="parity ")
        self.addCleanup(tmp.cleanup)
        self.data = Path(tmp.name)
        self.inspector = self.data / "unity"
        self.inspector.write_text('#!/bin/sh\ntest "$1" = preflight || exit 2\ncat "$2/info"\n')
        self.inspector.chmod(0o755)
        self.info = dict(status="data_found", data=tmp.name, version=17, engine="5.6.5p4",
                         levels=[2], fixed_step=1/60)

    def report(self, *system, code=0):
        (self.data / "info").write_text(json.dumps(self.info))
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

    def test_unknown_and_failed_preflight(self):
        self.assertIn("error", self.report("unknown", code=2))
        self.info["status"] = "not_found"
        self.assertIn("not_found", self.report(code=2)["error"])


if __name__ == "__main__":
    unittest.main()
