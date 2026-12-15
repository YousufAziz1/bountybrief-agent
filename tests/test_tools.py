import json
import unittest
from pathlib import Path

from bountybrief.agent import deterministic_brief
from bountybrief.tools import extract_facts, read_listing, score_listing

ROOT = Path(__file__).resolve().parents[1]


class TestTools(unittest.TestCase):
    def setUp(self):
        self.cortensor = (ROOT / "examples/cortensor-hackathon-5.md").read_text()
        self.scam = (ROOT / "examples/scammy-bounty.md").read_text()

    def test_read_listing_missing_file(self):
        self.assertIn("error", json.loads(read_listing("nope.md")))

    def test_extract_prizes_and_deadline(self):
        facts = json.loads(extract_facts(self.cortensor))
        self.assertIn("$1,150", facts["prize_mentions"])
        self.assertIn("December 19, 2026", facts["date_mentions"])
        self.assertTrue(any("deadline" in d.lower() for d in facts["deadline_lines"]))

    def test_cortensor_scores_go_with_lock_flag(self):
        scored = json.loads(score_listing(self.cortensor))
        self.assertEqual(scored["verdict"], "GO")
        self.assertIn("prize in locked/illiquid token", scored["red_flags"])

    def test_scam_scores_no_go(self):
        scored = json.loads(score_listing(self.scam))
        self.assertEqual(scored["verdict"], "NO-GO")
        self.assertTrue(any("seed phrase" in f for f in scored["red_flags"]))

    def test_brief_has_sections(self):
        brief = deterministic_brief(self.cortensor, "sample")
        for section in ("## Prize", "## Deadline", "## Red flags", "## Verdict"):
            self.assertIn(section, brief)


if __name__ == "__main__":
    unittest.main()
