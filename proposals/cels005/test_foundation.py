from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from study import action, connect
from .foundation import cards, SKILLS


class Foundation(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.db = connect("alpha", self.folder)
        self.addCleanup(self.db.close)
        self.day = date(2027, 12, 31)
        self.skill = SKILLS[1]

    def save(self, **fields):
        data = dict(op="foundation-save", day=self.day.isoformat(), consent=True,
                    status="Correct independently", skill=self.skill,
                    previous=cards(self.db).get(self.skill, {}).get("due"))
        data.update(fields)
        return action(self.db, data, self.day)

    def test_consent_and_boundaries(self):
        before = self.db.total_changes
        action(self.db, {"op": "foundation"}, self.day)
        for fields in [dict(consent=False), dict(consent=1), dict(consent=None),
                       dict(status="Skipped"), dict(status="Access barrier"),
                       dict(profile="beta"), dict(skill="k-unknown"),
                       dict(response="unwanted"), dict(day="2000-01-01")]:
            with self.assertRaises(ValueError):
                self.save(**fields)
        self.assertEqual(before, self.db.total_changes)
        self.assertFalse(cards(self.db))
        self.assertFalse(self.db.execute("SELECT 1 FROM sqlite_master WHERE name='foundation_cards'").fetchall())

    def test_schedule_and_overdue(self):
        for days in [1, 3, 7, 14, 30, 60, 120, 120]:
            entry = self.save()[self.skill]
            self.assertEqual(entry["due"], (self.day + timedelta(days=days)).isoformat())
            self.day += timedelta(days=days + 2)
        self.assertEqual(self.save(status="Correct with a hint")[self.skill]["stage"], 5)
        self.day += timedelta(days=60)
        self.assertEqual(self.save(status="Needs practice")[self.skill]["stage"], 0)
        for table in ["attempts", "judgements"]:
            self.assertFalse(self.db.execute("SELECT * FROM "+table).fetchall())

    def test_isolated_reopen_and_remove(self):
        first = self.save(status="Needs practice")
        self.assertEqual(set(first[self.skill]), {"skill","stage","due"})
        other = connect("beta", self.folder)
        self.addCleanup(other.close)
        self.assertFalse(action(other, {"op":"foundation"}, self.day)["cards"])
        reopened = connect("alpha", self.folder)
        self.addCleanup(reopened.close)
        self.assertEqual(cards(reopened), first)
        data = dict(op="foundation-remove", skill=self.skill, day=self.day.isoformat(),
                    previous="2028-01-01", consent=True)
        for bad in [dict(consent=False), dict(previous=None)]:
            with self.assertRaises(ValueError):
                action(reopened, {**data, **bad}, self.day)
        self.assertEqual(cards(self.db), first)
        self.assertFalse(action(reopened, data, self.day))
        self.assertFalse(cards(self.db))

    def test_duplicate_and_stale(self):
        first = self.save()
        with self.assertRaises(ValueError):
            self.save()
        self.day += timedelta(days=1)
        with self.assertRaises(ValueError):
            self.save(previous=None)
        self.assertEqual(cards(self.db), first)

    def test_graph_uses_existing_evidence(self):
        def advice():
            return action(self.db, {"op":"foundation"}, self.day)["advice"][self.skill]
        self.assertIn("Subtraction", advice()["Correct independently"])
        self.assertIn("Count", advice()["Needs practice"])
        self.db.executemany("INSERT INTO judgements VALUES (?,?,?,?)",
                            [(self.day.isoformat(), k, "M4", "fixture") for k in SKILLS])
        self.db.commit()
        tip = advice()["Correct independently"]
        self.assertIn("new setting", tip)
        self.assertNotIn("Subtraction", tip)
