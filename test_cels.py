import tempfile
import tomllib
import unittest
from datetime import date, timedelta
from pathlib import Path
from assessment.review import schedule, select
from validate import ROOT, validate


class Framework(unittest.TestCase):
    def test_coverage(self):
        from audit import coverage
        data = coverage(validate())
        self.assertEqual(sum(r["linked"] for r in data.values()), 37)
        self.assertEqual(sum(len(r["unlinked"]) for r in data.values()), 0)
        self.assertEqual(data["general"]["shared"], ["s-arithmetic"])
        self.assertEqual(data["infrastructure"]["shared"], ["s-programming"])
        self.assertTrue(all(r["linked"] for r in data.values()))

    def test_hierarchy(self):
        from hierarchy import lineage
        tables = validate()
        paths = [lineage(tables, key) for key in tables["subskills"]]
        for index, name in enumerate(("domains", "disciplines", "subjects", "skills", "subskills")):
            self.assertEqual({path[index] for path in paths}, set(tables[name]))
        self.assertEqual(lineage(tables, "u-linear-equations-01")[:-1],
                         ("general", "d-mathematics", "s-algebra", "k-linear-equations"))
        self.assertEqual(lineage(tables, "u-tariff-comparison-01")[2], "s-tariff-comparison")

    def test_project_activities(self):
        from hierarchy import lineage
        tables = validate()
        for project, info in tables["projects"].items():
            rows = [r for r in tables["activities"].values() if r["project"] == project]
            self.assertEqual(len(rows), 12)
            self.assertEqual({r["level"] for r in rows}, {f"L{i:02}" for i in range(1, 13)})
            self.assertEqual({lineage(tables, r["subskill"])[2] for r in rows},
                             set(info["subjects"].split(",")))

    def test_lapse_activity(self):
        criterion = validate()["activities"]["a-review-replay"]["criterion"]
        days = tomllib.loads((ROOT / "temporal/review.toml").read_text())["days"]
        stage, day = 3, date(2026, 1, 10)
        for outcome in ("failed", "independent"):
            stage, day = schedule(day, stage, outcome, days)
            self.assertIn(f"stage {stage} due {day}", criterion)

    def test_worksheets(self):
        from contextlib import redirect_stdout
        from io import StringIO
        from activities import render
        tables = validate()
        for project in tables["projects"]:
            for answers in (False, True):
                with redirect_stdout(StringIO()) as stream:
                    render(tables, project, answers)
                output = stream.getvalue()
                self.assertEqual(output.count("## L"), 12)
                for row in tables["activities"].values():
                    if row["project"] == project:
                        self.assertIn(row["prompt"], output)
                        self.assertEqual(row["criterion"] in output, answers)

    def test_advanced_matrix(self):
        from hierarchy import lineage
        tables = validate()
        rows = list(tables["activities"].values())
        self.assertEqual(len(rows), 96)
        self.assertEqual({lineage(tables, r["subskill"])[2] for r in rows}, set(tables["subjects"]))
        for row in rows:
            if row["level"] == "L12":
                self.assertIn("independent reproduction", row["criterion"])

    def test_snapshot(self):
        validate()

    def test_rejected_edits(self):
        edits = [
            ("projects/activities.tsv", "L12", "L11"),
            ("projects/activities.tsv", "u-chord-analysis-l08", "u-word-segmentation-l09"),
            ("projects/activities.tsv", "L01", "L02"),
            ("projects/activities.tsv", "u-script-recognition-01", "u-subtraction-01"),
            ("projects/activities.tsv", "u-script-recognition-01", "u-unknown"),
            ("projects/activities.tsv", "L01", "L13"),
            ("projects/activities.tsv", "\trose", "\tunknown"),
            ("registry/skills.tsv", "s-algebra", "s-arithmetic"),
            ("registry/skills.tsv", "s-algebra", "s-algebra,s-english"),
            ("registry/subskills.tsv", "\tk-addition", "\tk-absent"),
            ("registry/subskills.tsv", "u-addition-01", "k-addition"),
            ("registry/subskills.tsv", "\tk-addition", "\tk-subtraction"),
            ("registry/subjects.tsv", "s-spanish", "d-spanish"),
            ("registry/subjects.tsv", "d-languages", "d-languages,d-music"),
            ("registry/subjects.tsv", "Spanish", "ENGLISH"),
            ("projects/projects.tsv", "s-energy", "s-arithmetic"),
            ("projects/projects.tsv", "s-energy", "d-physics"),
            ("registry/subjects.tsv", "s-spanish", "s-english"),
            ("registry/subjects.tsv", "Spanish", "English"),
            ("registry/subjects.tsv", "d-languages", "d-invalid"),
            ("projects/projects.tsv", "s-energy", "s-unknown"),
            ("projects/projects.tsv", "high", "low"),
            ("research/hfil.toml", "false", "true"),
            ("temporal/review.toml", "1, 3", "1, 1"),
            ("manifest.toml", "branch =", "branch [",),
            ("progression/levels.tsv", "L12", "L13"),
            ("assessment/mastery.tsv", "Beginner", "Expert"),
            ("domains/domains.tsv", "General", "Other"),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for pattern in ("*.toml", "*.tsv"):
                for src in ROOT.rglob(pattern):
                    dst = root / src.relative_to(ROOT)
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    dst.write_bytes(src.read_bytes())
            validate(root)
            for path, old, new in edits:
                with self.subTest(path=path, old=old):
                    target = root / path
                    original = target.read_text(encoding="utf8")
                    target.write_text(original.replace(old, new, 1), encoding="utf8")
                    with self.assertRaises((ValueError, KeyError)):
                        validate(root)
                    target.write_text(original, encoding="utf8")

    def test_intervals(self):
        day = date(2026, 1, 1)
        days = tomllib.loads((ROOT / "temporal/review.toml").read_text())["days"]
        for stage, result, expected, wait in [(3, "failed", 0, 1), (2, "assisted", 1, 3),
                                               (0, "independent", 1, 3), (6, "independent", 6, 120)]:
            self.assertEqual(schedule(day, stage, result, days), (expected, day + timedelta(days=wait)))
        with self.assertRaises(ValueError):
            schedule(day, 0, "absent", days)

    def test_daily_queue(self):
        day = date.today()
        items = [("new", None, False), ("due", day, False), ("weak", None, True),
                 ("due", day, True), ("later", day + timedelta(days=1), False)]
        self.assertEqual(select(day, items, 5), ["due", "weak", "new"])
        self.assertEqual(select(day, items, 2, ["due"]), ["weak"])
