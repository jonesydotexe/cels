import unittest
from contextlib import closing, redirect_stdout
from datetime import date, timedelta
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from learn import PATHS, TASKS, assess, connect, latest, plan, practise, report, save


class Learner(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name)
        self.db = connect("alpha", self.path)
        self.addCleanup(self.db.close)
        self.day = date(2026, 1, 1)
        self.key = plan(self.db, self.day)[0][0]
        self.skill = PATHS[self.key][3]
        self.ok = ("work A", "independent", "")

    def record(self, offset, answer=None):
        save(self.db, self.day + timedelta(days=offset), {self.key: answer or self.ok})
        return latest(self.db, "attempts")[self.key]

    def test_persistence_and_isolation(self):
        self.assertEqual(self.record(0)["due"], "2026-01-02")
        with closing(connect("alpha", self.path)) as other:
            self.assertEqual(latest(other, "attempts")[self.key]["response"], "work A")
            with self.assertRaises(ValueError):
                save(other, self.day, {self.key: self.ok})
        with closing(connect("beta", self.path)) as other:
            self.assertFalse(latest(other, "attempts"))
        with self.assertRaises(ValueError):
            connect("../escape", self.path)

    def test_limits(self):
        batches = plan(self.db, self.day)
        self.assertEqual(len(batches), 5)
        self.assertEqual(len({PATHS[b[0]][2] for b in batches}), 5)
        for batch in batches:
            save(self.db, self.day, {batch[0]: self.ok})
        self.assertFalse(plan(self.db, self.day))
        self.assertEqual(len(plan(self.db, self.day + timedelta(days=1))), 5)

    def test_due_and_lapse(self):
        self.record(0)
        self.assertEqual(plan(self.db, self.day + timedelta(days=1))[0], [self.key])
        self.assertEqual(self.record(1)["due"], "2026-01-05")
        self.assertEqual(self.record(4)["stage"], 2)
        self.assertEqual(self.record(11, ("B", "assisted", "hint"))["stage"], 1)
        self.assertEqual(self.record(14, ("C", "failed", "fix"))["due"], "2026-01-16")
        self.assertFalse(latest(self.db, "judgements"))
        with self.assertRaises(ValueError):
            assess(self.db, self.day + timedelta(days=14), self.skill, "M3", "C")

    def test_delayed_mastery(self):
        self.record(0)
        assess(self.db, self.day, self.skill, "M4", "novel task A")
        with self.assertRaises(ValueError):
            assess(self.db, self.day, self.skill, "M5", "same evidence")
        later = self.day + timedelta(days=9)
        with redirect_stdout(StringIO()) as output:
            report(self.db, later)
        self.assertIn("overdue", output.getvalue())
        self.assertIn("M4", output.getvalue())
        self.record(9, ("transfer B", "independent", ""))
        assess(self.db, later, self.skill, "M5", "transfer B")
        self.assertEqual(latest(self.db, "judgements")[self.skill]["state"], "M5")

    def test_batch_rollback(self):
        other = next(k for k in TASKS if k != self.key and PATHS[k][2] == PATHS[self.key][2])
        self.record(0)
        tomorrow = self.day + timedelta(days=1)
        self.assertEqual(plan(self.db, tomorrow, other), [[self.key, other]])
        with self.assertRaises(ValueError):
            save(self.db, tomorrow, {self.key: self.ok, other: ("x", "failed", "")})
        self.assertEqual(latest(self.db, "attempts")[self.key]["day"], self.day.isoformat())
        save(self.db, tomorrow, {self.key: self.ok, other: self.ok})
        self.assertEqual(len(latest(self.db, "attempts")), 2)

    def test_interactive(self):
        with redirect_stdout(StringIO()) as output, patch("builtins.input", side_effect=self.ok):
            practise(self.db, self.day, [self.key])
        self.assertIn("2026-01-02", output.getvalue())
        self.assertIn(TASKS[self.key]["criterion"], output.getvalue())
