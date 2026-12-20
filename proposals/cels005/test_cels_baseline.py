"""CELS-001. Run python3 -B -m unittest from the checkout root."""
import csv
from datetime import date, timedelta
from pathlib import Path
import tomllib
import unittest
from assessment.review import schedule

ROOT = Path(__file__).resolve().parents[2]

def config(path):
    return tomllib.loads((ROOT / path).read_text(encoding="utf-8"))

manifest = config("manifest.toml")

def rows(key):
    with (ROOT / manifest["tables"][key]).open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))

class Baseline(unittest.TestCase):
    def test_structure(self):
        for key, count in dict(domains=8, levels=12, mastery=6, pathways=5).items():
            with self.subTest(key=key):
                ids = [r["id"] for r in rows(key)]
                self.assertEqual(len(ids), count)
                self.assertEqual(len(set(ids)), count)
                self.assertTrue(all(i.strip() for i in ids))

    def test_portfolio(self):
        expected = {
            "general": ("rose", "high"),
            "home": ("domestic-energy-laboratory", "high"),
            "education": ("errorbook", "high"),
            "infrastructure": ("anthro.software", "high"),
            "food": ("household-food-management", "medium"),
            "defence": ("navigation-conditioning", "medium"),
            "care": ("social-care-mapping", "low"),
            "medics": ("anatomy-physiology", "low"),
        }
        self.assertEqual({r["id"] for r in rows("domains")}, set(expected))
        projects = rows("projects")
        for domain, pair in expected.items():
            self.assertEqual([(r["id"], r["priority"]) for r in projects
                              if r["domain"] == domain and r["id"] == pair[0]], [pair])
        self.assertNotIn("hfil", [r["id"] for r in projects])

    def test_authority(self):
        authority = manifest["authority"]
        adopted = set(authority["adopted"])
        self.assertTrue({"domains","level_count","mastery_states","pathway_count",
                         "project_priorities","adaptive_review","hfil_status"} <= adopted)
        self.assertTrue(adopted.isdisjoint(authority["proposed"]))
        self.assertTrue({"activities","skills","subskills","level_mappings",
                         "pathway_labels"} <= set(authority["proposed"]))
        fork = config(manifest["research"])
        self.assertEqual(fork["id"], "hfil")
        self.assertIs(fork["starred"], True)
        self.assertIs(fork["active"], False)

    def test_review_transitions(self):
        days = config(manifest["review"])["days"]
        self.assertEqual(days, [1,3,7,14,30,60,120])
        for day in (date(2027,12,31), date(2028,2,28)):
            for stage in range(7):
                for outcome, target in dict(independent=min(6,stage+1),
                                            assisted=max(0,stage-1), failed=0).items():
                    with self.subTest(day=day, stage=stage, outcome=outcome):
                        self.assertEqual(schedule(day, stage, outcome, days),
                                         (target, day + timedelta(days=days[target])))

    def test_invalid_review(self):
        for stage, outcome in [(-1,"failed"), (7,"independent"), (0,"unknown")]:
            with self.assertRaises(ValueError):
                schedule(date(2027,1,1), stage, outcome, config(manifest["review"])["days"])
