"""Test the automatic figure report and live overlay in a private save directory."""
import json
from pathlib import Path
import runpy
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PLAY = ROOT / "tools/play"


def main():
    new = runpy.run_path(str(PLAY))["NEW"]
    with tempfile.TemporaryDirectory() as tmp:
        cmd = [str(PLAY), "run", "--out", tmp, "--saves", tmp, "intro", "site:3", *new,
               'until:"act": "seat"', "wait:1", "F8", "wait:0.3", "shot:panel", "F8",
               "space", 'until:"scene": null', "wait:1", "shot:awake"]
        run = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True, timeout=150)
        result = json.loads(run.stdout)
        assert result["ok"], (result.get("failed_step"), result.get("error"), result.get("log"))
        report = json.loads((Path(tmp) / "forest-blood/figure-report.json").read_text())
        states = {step["step"]: step["state"] for step in result["steps"] if "shot" in step}
        panel, awake = states["shot:panel"], states["shot:awake"]
        assert panel["figures"] == report == awake["figures"]
        assert panel["figure_panel"] and not awake["figure_panel"]
        assert all(link["vertices"] > 0 and link["material_slots"] > 0 for link in report["links"])
        for role in ("player arms", "passenger"):
            matches = [link for link in report["links"] if link["role"] == role]
            assert matches and all(link["bones"] == link["linked_bones"] > 0 for link in matches)
        assert report["arms"] and report["axe"] and report["axe_clips"], report
        assert report["attendant"] and report["weapon_socket"] and report["wreck_markers"] > 0, report
        assert report["animal_models"] > 0 and report["animal_instances"] > 0, report
        assert report["animated_species"] == report["animal_models"] == 3, report
        for species in ("rabbitGo", "deerGo", "turtleGo"):
            link = next(l for l in report["links"] if l["role"] == species)
            assert link["linked_bones"] == link["bones"] > 0, link
        assert any(gap["code"] == "N104" for gap in report["gaps"])
        assert panel["passenger_draws"] == report["passengers"] > 0, report
        assert report["seat_cycles"] == 5, report
        mappings = runpy.run_path(str(ROOT / "tools/clip_report.py"))["BINDINGS"]
        expected = {key for (_, key), role in mappings.items() if role.startswith(("hold ", "strike ", "carry", "hand "))}
        assert len(expected) == 41 and set(report["hand_actions"]) == expected, report
        companion = any(link["role"] == "seat companion" and link["bones"] == link["linked_bones"] > 0
                        for link in report["links"])
        assert any(gap["code"] == "N103" for gap in report["gaps"]) == (not companion)
        assert awake["passenger_draws"] == 0
        for gap in report["gaps"]:
            assert all(gap.get(field) for field in ("code", "archive", "owner", "action")), gap
        print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
