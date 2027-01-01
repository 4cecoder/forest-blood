"""Linux Steam discovery. Run after building ./unity. No installation required."""
import json
import os
from pathlib import Path
import runpy
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


class SteamDiscovery(unittest.TestCase):
    def test_linux_locations(self):
        for base in (".local/share/Steam", ".steam/steam", ".steam/root",
                     ".var/app/com.valvesoftware.Steam/.local/share/Steam",
                     "snap/steam/common/.local/share/Steam"):
            with self.subTest(base=base), tempfile.TemporaryDirectory() as home:
                game = Path(home, base, "steamapps/common/The Forest")
                data = game / "TheForest_Data"
                data.mkdir(parents=True)
                (data / "globalgamemanagers").touch()
                with patch.dict(os.environ, HOME=home):
                    install = runpy.run_path(str(ROOT / "tools/play"))["STEAM"]
                    result = subprocess.run([ROOT / "unity", "preflight", install],
                                            capture_output=True, text=True)
                    self.assertIn(str(data), json.loads(result.stdout)["candidates"])

    def test_doctor_preserves_explicit_missing_root(self):
        doctor = runpy.run_path(str(ROOT / "tools/play"))["doctor"]
        with tempfile.TemporaryDirectory() as home, patch("subprocess.run") as launch:
            missing = str(Path(home, "missing"))
            launch.return_value.stdout = "{}"
            launch.return_value.returncode = 0
            doctor({"binary": "forest-view", "install": missing})
            self.assertEqual(launch.call_args.args[0], ["forest-view", "--preflight", missing])

    def test_snap_manifest(self):
        with tempfile.TemporaryDirectory() as home:
            steam = Path(home, "snap/steam/common/.local/share/Steam/steamapps")
            steam.mkdir(parents=True)
            lib = Path(home, "Second Library")
            data = lib / "steamapps/common/The Forest/TheForest_Data"
            data.mkdir(parents=True)
            (data / "globalgamemanagers").touch()
            (steam / "libraryfolders.vdf").write_text(f'"libraryfolders" {{ "1" {{ "path" "{lib}" }} }}')
            with patch.dict(os.environ, HOME=home):
                install = runpy.run_path(str(ROOT / "tools/play"))["STEAM"]
            result = subprocess.run([ROOT / "unity", "preflight", install], env=dict(os.environ, HOME=home),
                                    capture_output=True, text=True)
            self.assertIn(str(data), json.loads(result.stdout)["candidates"])


if __name__ == "__main__":
    unittest.main()
