from contextlib import closing
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import learner_backup as backup
from learn import connect
from study import action
from .progress import snapshot, ROOTS


class RoseReviews(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.folder = self.home / "profiles"
        self.db = connect("alpha", self.folder)
        self.addCleanup(self.db.close)
        self.day = date(2027, 12, 31)

    def save(self, key="RV-001", **overrides):
        previous = snapshot(self.db, self.day)["latest"].get(key)
        fields = dict(op="rose-save", canonical_id=key, day=self.day.isoformat(),
                      previous=previous, mode="Recognition", outcome="independent", consent=True)
        fields.update(overrides)
        return action(self.db, fields, self.day)

    def test_no_implicit_writes(self):
        action(self.db, {"op":"foundation"}, self.day)
        for bad in (dict(consent=1),dict(consent=False),dict(profile="beta"),
                    dict(response="answer"),dict(outcome="Skipped"),dict(outcome="Access barrier"),
                    dict(canonical_id="RV-009"),dict(canonical_id="cels:be"),dict(mode="other"),
                    dict(day="2000-01-01")):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.save(**bad)
        self.assertEqual(self.db.total_changes,0)
        self.assertFalse(self.db.execute("SELECT 1 FROM sqlite_master WHERE name='rose_history'").fetchall())

    def test_shared_timeline(self):
        for i, days in enumerate((1,3,7,14,30,60,120,120)):
            entry = self.save(mode="Retrieval" if i%2 else "Recognition")["latest"]["RV-001"]
            self.assertEqual(entry["due"], (self.day+timedelta(days=days)).isoformat())
            with self.assertRaises(ValueError):
                self.save(mode="Retrieval")
            self.day += timedelta(days=days+1)
        with self.assertRaises(ValueError):
            self.save(previous=None)
        self.assertEqual(self.save(outcome="assisted")["latest"]["RV-001"]["stage"],5)
        self.day += timedelta(days=60)
        result = self.save(outcome="failed")
        self.assertEqual(result["latest"]["RV-001"]["stage"],0)
        self.assertEqual([x["outcome"] for x in result["errors"]],["failed","assisted"])
        for table in ("attempts","judgements"):
            self.assertFalse(self.db.execute("SELECT * FROM "+table).fetchall())

    def test_stage_limits_and_priority(self):
        first = self.save()
        self.assertIsNone(first["suggestions"][1])
        self.assertEqual(first["suggestions"][8]["canonical_id"], "RV-002")
        self.save("RV-002",outcome="failed")
        self.day += timedelta(days=1)
        tips = snapshot(self.db,self.day)["suggestions"]
        self.assertEqual(tips[1]["mode"],"Retrieval")
        self.assertEqual(tips[2]["canonical_id"],"RV-002")
        self.assertEqual(tips[8]["mode"],"Recognition")
        self.day += timedelta(days=1)
        self.save("RV-003",outcome="failed")
        self.day += timedelta(days=1)
        self.assertEqual(snapshot(self.db,self.day)["suggestions"][8]["canonical_id"],"RV-002")

    def test_restore_delete_and_isolation(self):
        for key in ROOTS:
            self.save(key,outcome="assisted")
        path = self.home/"backup.json"
        backup.export("alpha",path,self.folder)
        rows = backup.load(path)
        self.assertEqual(backup.version(rows),3)
        self.assertEqual(len(rows["rose_history"]),8)
        backup.restore(path,"beta",self.folder)
        old = snapshot(self.db,self.day)
        with closing(connect("beta",self.folder)) as db:
            self.assertEqual(snapshot(db,self.day),old)
            data = dict(op="rose-remove",canonical_id="RV-001",previous=old["latest"]["RV-001"],
                        day=self.day.isoformat(),consent=False)
            with self.assertRaises(ValueError):
                action(db,data,self.day)
            data["consent"]=True
            self.assertEqual(len(action(db,data,self.day)["errors"]),7)
        self.assertEqual(snapshot(self.db,self.day),old)

    def test_invalid_history_rejected(self):
        self.save(outcome="failed")
        rows = backup.snapshot(backup.profile("alpha",self.folder))
        for field, value in (("canonical_id","RV-999"),("stage",True),("stage",6),
                             ("due","2028-01-06"),("mode","unknown"),("outcome","skip"),
                             ("response","unexpected")):
            row = dict(rows["rose_history"][0])
            row[field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                backup.decode(backup.encode(dict(rows,rose_history=[row])))
        with self.assertRaises(ValueError):
            backup.decode(backup.encode(dict(rows,rose_history=rows["rose_history"]*2)))
