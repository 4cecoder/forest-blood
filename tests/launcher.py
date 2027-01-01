"""Test the Linux launcher with stand-ins, without Steam, graphics or the compiler."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


class Launcher(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="forest launcher ")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.launcher = self.root / "forest"
        shutil.copy2(Path(__file__).resolve().parents[1] / "forest", self.launcher)

    def launch(self, *args):
        return subprocess.run([self.launcher, *args], cwd="/", capture_output=True, text=True)

    def stub(self, name):
        target = self.root / name
        target.parent.mkdir(exist_ok=True)
        target.write_text('#!/bin/sh\n' + r'printf "%s\n" "$0" "$@"' + '\nexit 17\n')
        target.chmod(0o755)

    def test_routes(self):
        for binary, args, forwarded in [
            ("forest-view", [], []),
            ("forest-view", ["play", "/mnt/My Games", "2"], ["/mnt/My Games", "2"]),
            ("forest-view", ["doctor", "--plain"], ["--preflight", "--plain"]),
            ("unity", ["inspect", "skin-report", "my file"], ["skin-report", "my file"]),
            ("tools/play", ["live", "--install", "game dir"], ["live", "--install", "game dir"]),
        ]:
            self.stub(binary)
            result = self.launch(*args)
            self.assertEqual(result.returncode, 17)
            self.assertEqual(result.stdout.splitlines(), [str(self.root / binary), *forwarded])

    def test_missing_and_unknown(self):
        self.assertEqual(self.launch("--help").returncode, 0)
        self.assertEqual(self.launch("unknown").returncode, 2)
        self.assertEqual(self.launch("inspect").returncode, 127)
        self.assertIn("build inspector", self.launch("inspect").stderr)

    def test_separate_builds(self):
        self.stub("tools/inspector.sh")
        for name, entry, binary in [("viewer", "viewer.main", "forest-view"),
                                     ("inspector", "inspector.main", "unity")]:
            result = self.launch("build", name)
            self.assertEqual(result.stdout.splitlines()[1:], ["build", entry, "--release", "-o", str(self.root / binary)])
        self.assertEqual(self.launch("build", "bad").returncode, 2)


if __name__ == "__main__":
    unittest.main()
