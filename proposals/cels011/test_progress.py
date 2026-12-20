from contextlib import closing
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import learner_backup as backup
from learn import connect
from study import action
from .progress import progress, history, UNITS


class GeneralHistory(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.folder = self.base / "profiles"
        self.db = connect("alpha", self.folder)
        self.addCleanup(self.db.close)
        self.day = date(2027, 12, 31)

    def save(self, **fields):
        key = fields.get("unit", "lit-01")
        old = progress(self.db, self.day)["latest"].get(key)
        data = dict(op="general-save", unit=key, day=self.day.isoformat(),
                    outcome="independent", previous=old, consent=True)
        data.update(fields)
        return action(self.db, data, self.day)

    def test_opt_in_and_boundary(self):
        for args in [dict(consent=False),dict(consent=1),dict(outcome="Skipped"),
                     dict(outcome="Access barrier"),dict(response="private"),
                     dict(profile="beta"),dict(day="2000-01-01"),dict(unit="unknown")]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                self.save(**args)
        self.assertFalse(history(self.db))
        self.assertFalse(self.db.execute("SELECT 1 FROM sqlite_master WHERE name='general_history'").fetchall())

    def test_spacing_and_mistakes(self):
        for days in (1,3,7,14,30,60,120,120):
            entry = self.save()["latest"]["lit-01"]
            self.assertEqual(entry["due"], (self.day+timedelta(days=days)).isoformat())
            self.day += timedelta(days=days+1)
        self.assertEqual(self.save(outcome="assisted")["latest"]["lit-01"]["stage"],5)
        self.day += timedelta(days=60)
        result = self.save(outcome="failed")
        self.assertEqual(result["latest"]["lit-01"]["stage"],0)
        self.assertEqual([r["outcome"] for r in result["errors"]],["failed","assisted"])
        for table in ("attempts","judgements"):
            self.assertEqual(self.db.execute("SELECT count(*) FROM "+table).fetchone()[0],0)

    def test_repeated_support_due_priority_and_reset(self):
        self.save(unit="lit-02",outcome="failed")
        self.day += timedelta(days=1)
        result=self.save(unit="lit-02",outcome="assisted")
        self.assertEqual(result["suggestion"]["unit"],"lit-01")
        self.assertTrue(result["suggestion"]["repeated"])
        self.assertTrue(result["suggestion"]["practice"])
        self.day=date.fromisoformat(result["latest"]["lit-02"]["due"])
        self.assertEqual(progress(self.db,self.day)["suggestion"]["reason"],"Due for review")
        result=self.save(unit="lit-02")
        self.assertFalse(result["suggestion"].get("repeated"))
        self.assertEqual(len(result["errors"]),2)

    def test_adaptation_and_stale_writes(self):
        self.assertEqual(self.save()["suggestion"]["unit"],"lit-02")
        with self.assertRaises(ValueError):
            self.save()
        result = self.save(unit="rea-03", outcome="failed")
        self.assertEqual(result["suggestion"]["unit"],"rea-02")
        self.day += timedelta(days=1)
        self.assertEqual(progress(self.db,self.day)["suggestion"]["reason"],"Due for review")
        with self.assertRaises(ValueError):
            self.save(previous=None)
        self.assertEqual(len(history(self.db)),2)

    def test_upper_level_routes(self):
        for strand in ("lit", "num", "rea"):
            for level in (3, 4):
                result = self.save(unit=f"{strand}-0{level}")
                self.assertEqual(result["suggestion"]["unit"], f"{strand}-0{level+1}")
            result = self.save(unit=strand+"-06", outcome="failed")
            self.assertEqual(result["suggestion"]["unit"], strand+"-05")


    def test_independent_histories_and_deletion(self):
        for key in UNITS:
            self.save(unit=key, outcome="assisted")
        first = history(self.db)[0]
        self.assertEqual(len(history(self.db)),18)
        with closing(connect("beta",self.folder)) as other:
            self.assertEqual(history(other),[])
        data = dict(op="general-remove",unit=first["unit"],day=self.day.isoformat(),
                    previous=first,consent=False)
        with self.assertRaises(ValueError):
            action(self.db,data,self.day)
        data["consent"] = True
        result = action(self.db,data,self.day)
        self.assertNotIn(first["unit"],result["latest"])
        self.assertEqual(len(result["errors"]),17)

    def test_v1_v2_recovery_and_corruption(self):
        target = self.base / "learner.json"
        self.assertEqual(backup.version(backup.snapshot(backup.profile("alpha",self.folder))),1)
        self.save(outcome="failed")
        self.day += timedelta(days=1)
        self.save()
        backup.export("alpha",target,self.folder)
        data = backup.load(target)
        self.assertEqual(backup.version(data),2)
        backup.restore(target,"beta",self.folder)
        with closing(connect("beta",self.folder)) as db:
            self.assertEqual(progress(db,self.day),progress(self.db,self.day))
        for key, value in [("stage",4), ("unit","fake"), ("outcome","skip"),
                           ("day","2027-12-31"),("due","2028-03-01")]:
            data = backup.load(target)
            data["general_history"][-1][key]=value
            with self.subTest(key=key), self.assertRaises(ValueError):
                backup.decode(backup.encode(data))
