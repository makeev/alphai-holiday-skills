import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

from skills_ref import read_properties, validate

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
TIMELINE = SKILLS / "insider-conviction/scripts/timeline.py"


class SkillsTests(unittest.TestCase):
    def test_agent_skills_and_codex_metadata(self):
        for folder in sorted(SKILLS.iterdir()):
            with self.subTest(skill=folder.name):
                self.assertEqual(validate(folder), [])
                metadata = read_properties(folder)
                self.assertEqual(metadata.name, folder.name)
                self.assertNotRegex(metadata.description, r"[<>]")

    def test_press_searches_find_a_single_risk(self):
        text = (SKILLS / "portfolio-checkup/SKILL.md").read_text()
        block = re.search(r"```text\n(.*?)\n\s*```", text, re.DOTALL).group(1)
        queries = [[term.strip().strip('"') for term in line.split(" OR ")]
                   for line in block.strip().splitlines()]
        for headline in ("Issuer receives subpoena", "Issuer discloses a material weakness",
                         "Auditor raises going concern question", "Issuer announces product recall",
                         "S&P puts issuer's credit rating on watch"):
            with self.subTest(headline=headline):
                self.assertTrue(any(term in headline.lower() for group in queries for term in group))
        for noise in ("material delivered", "ceo said i do not recall", "analyst downgrades issuer to hold"):
            with self.subTest(noise=noise):
                self.assertFalse(any(term in noise for group in queries for term in group))


class TimelineTests(unittest.TestCase):
    def run_timeline(self, floor, complete):
        buyers = [
            {"role": "independent", "first_date": "2026-10-27", "last_date": "2026-10-27"},
            {"role": "independent", "first_date": "2026-11-15", "last_date": "2026-11-18"},
            {"role": "plan_like", "first_date": "2026-09-01", "last_date": "2026-12-01"},
        ]
        hits = [
            ("too_old", "2026-10-13T03:59:59Z"),
            ("window_start", "2026-10-13T04:00:00Z"),
            ("night_before", "2026-10-27T02:00:00Z"),
            ("first_day", "2026-10-27T04:00:00Z"),
            ("results", "2026-10-29T20:00:00Z"),
            ("last_day", "2026-11-19T04:59:59Z"),
            ("next_day", "2026-11-19T05:00:00Z"),
        ]
        packet = {"cluster": {"buyers_detail": buyers}, "archive_floor": floor,
                  "search_complete": complete,
                  "items": [{"uid": uid, "time_published": stamp} for uid, stamp in hits]}
        result = subprocess.run([sys.executable, str(TIMELINE)], text=True,
                                input=json.dumps(packet), capture_output=True, check=True)
        return json.loads(result.stdout)

    def test_first_purchase_and_market_day_boundaries(self):
        groups = self.run_timeline("2026-10-13T04:00:00Z", True)
        self.assertEqual(groups["before_coverage"], "complete")
        self.assertEqual(groups["before"], ["window_start", "night_before"])
        self.assertEqual(groups["during"], ["first_day", "results", "last_day"])
        self.assertEqual(groups["after"], ["next_day"])

    def test_limits_do_not_turn_missing_evidence_into_quiet(self):
        for floor, complete, expected in (
            ("2026-10-01T00:00:00Z", False, "partial"),
            ("2026-10-13T04:00:01Z", True, "partial"),
            ("2026-10-27T04:00:00Z", True, "outside_archive"),
        ):
            with self.subTest(floor=floor, complete=complete):
                groups = self.run_timeline(floor, complete)
                self.assertEqual(groups["before_coverage"], expected)
                self.assertIn("results", groups["during"])
