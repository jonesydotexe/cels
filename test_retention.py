import unittest
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

import learner_backup as backup
from study import action, connect


class Retention(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / "profiles"
        self.db = connect("alpha", self.folder)
        self.addCleanup(self.db.close)
        self.day = date(2027, 12, 31)
        self.old = None

    def save(self, variant, **extra):
        data = dict(op="retention-save", consent=True, previous=self.old, variant=variant,
                    unit="lit-01", outcome="independent", day=self.day.isoformat())
        data.update(extra)
        self.old = action(self.db, data, self.day)["lit-01"][-1]

    def test_consent_schedule_isolation(self):
        for args in [dict(consent=False), dict(consent=1), dict(answer="raw"),
                     dict(outcome="skipped"), dict(unit="unknown"), dict(day="2027-12-30")]:
            with self.assertRaises(ValueError):
                self.save("A", **args)
        self.assertEqual(self.db.total_changes, 0)
        self.save("A")
        with self.assertRaises(ValueError):
            self.save("B")
        for variant, interval in zip("BABABA", [3,7,14,30,60,120]):
            self.day = date.fromisoformat(self.old["due"])
            for v, args in [(self.old["variant"], {}), (variant, dict(previous=None))]:
                with self.assertRaises(ValueError):
                    self.save(v, **args)
            self.save(variant)
            self.assertEqual(self.old["due"], (self.day+timedelta(days=interval)).isoformat())
        self.day = date.fromisoformat(self.old["due"])
        self.save("B", outcome="failed")
        self.assertEqual(self.old["stage"], 0)
        state = action(self.db, {"op":"state"}, self.day)
        self.assertEqual(state["reviews"][0]["source"], "Retention")
        self.assertFalse(state["marks"] or state["history"] or state["general_progress"]["latest"])
        with closing(connect("beta", self.folder)) as other:
            self.assertFalse(action(other, {"op":"foundation"}, self.day)["retention"])
        self.assertEqual(action(self.db, dict(op="retention-remove", unit="lit-01",
            previous=self.old, consent=True, day=self.day.isoformat()), self.day), {})

    def test_diagnostic_removal_preserves_distinct_retention_consent(self):
        self.save("A")
        fields = dict(day=self.day.isoformat(), unit="lit-01", consent=True)
        saved = action(self.db, dict(fields, op="general-save", previous=None,
                                     outcome="failed"), self.day)
        action(self.db, dict(fields, op="general-remove",
                             previous=saved["latest"]["lit-01"]), self.day)
        state = action(self.db, {"op": "state"}, self.day)
        self.assertFalse(state["general_progress"]["errors"])
        self.assertFalse(state["general_progress"]["latest"])
        self.assertEqual([(r["source"], r["key"]) for r in state["reviews"]],
                         [("Retention", "lit-01")])

    def test_v4_restore_and_tampering(self):
        self.save("A")
        self.day += timedelta(days=1)
        self.save("B")
        path = self.folder.parent / "archive.json"
        backup.export("alpha", path, self.folder)
        self.assertEqual(backup.version(backup.load(path)), 4)
        backup.restore(path, "beta", self.folder)
        self.assertEqual(backup.snapshot(backup.profile("beta", self.folder)), backup.load(path))
        for key, value in [("variant","A"), ("day","2027-12-31"), ("stage",0),
                           ("due","2028-01-02"), ("outcome","assisted")]:
            data = backup.load(path)
            data["retention_history"][-1][key] = value
            with self.assertRaises(ValueError):
                backup.decode(backup.encode(data))
