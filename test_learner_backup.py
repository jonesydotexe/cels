from contextlib import closing
from datetime import date, timedelta
import json
import hashlib
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import learner_backup as b
from learn import assess, connect, plan, save, PATHS
from proposals.cels005.foundation import change


class Backup(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.folder = self.home / ".cels"
        self.archive = self.home / "data.json"
        self.source = b.profile("alpha", self.folder)
        self.target = b.profile("beta", self.folder)
        when = date(2026, 12, 31)
        with closing(connect("alpha", self.folder)) as db:
            key = plan(db, when)[0][0]
            skill = PATHS[key][3]
            for i, state in enumerate(("M4", "M5")):
                today = when + timedelta(days=i)
                save(db, today, {key: ("答案 · synthetic", "independent", "")})
                assess(db, today, skill, state, "fixture")
            save(db, when + timedelta(days=4), {key: ("sample", "failed", "retry")})
            change(db, when, dict(op="foundation-save", day=when.isoformat(), consent=True,
                                  status="Needs practice", previous=None, skill="k-addition"))
        b.export("alpha", self.archive, self.folder)

    def test_round_trip(self):
        b.restore(self.archive, "beta", self.folder)
        self.assertEqual(b.snapshot(self.target), b.snapshot(self.source))
        self.assertNotIn("alpha", self.archive.read_text())
        for path in (self.archive, self.target):
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        with closing(connect("beta", self.folder)) as db, db:
            db.execute("DELETE FROM foundation_cards")
        self.assertEqual(len(b.snapshot(self.source)["foundation_cards"]), 1)

    def test_older_profile_without_cards(self):
        with closing(connect("legacy", self.folder)):
            pass
        other = self.home / "legacy.json"
        b.export("legacy", other, self.folder)
        b.restore(other, "beta", self.folder)
        self.assertEqual(b.snapshot(self.target), {k: [] for k in b.FIELDS})

    def test_cli(self):
        target = self.home / "copy.json"
        def run(*args):
            return subprocess.run([sys.executable, "-B", "learner_backup.py", *args],
                                  env={**os.environ, "HOME": str(self.home)},
                                  capture_output=True, text=True)
        self.assertEqual(run("export", target, "--profile", "alpha").returncode, 0)
        self.assertIn("attempts 3", run("check", target).stdout)
        self.assertEqual(run("restore", target, "--new-profile", "beta").returncode, 0)
        self.assertNotEqual(run("restore", target, "--new-profile", "alpha").returncode, 0)
        self.assertEqual(b.snapshot(self.target), b.snapshot(self.source))

    def test_corruption(self):
        raw = self.archive.read_bytes()
        for damaged in (raw[:-9], b"\xff", raw.replace(b"synthetic", b"changed"),
                        raw.replace(b'"version":1', b'"version":2'),
                        raw.replace(b'"version":1', b'"version":1,"version":1'),
                        b"["*2500+b"]"*2500, b'{"payload":NaN}', b"{}"):
            self.archive.write_bytes(damaged)
            with self.assertRaises(ValueError):
                b.restore(self.archive, "beta", self.folder)
            self.assertFalse(self.target.exists())
        self.archive.write_bytes(raw)
        with patch.object(b, "LIMIT", len(raw)-1), self.assertRaises(ValueError):
            b.load(self.archive)

    def test_unknown_version_even_with_valid_checksum(self):
        payload = json.loads(self.archive.read_bytes())["payload"]
        for version in (False, True, 2, "1"):
            payload["version"] = version
            checksum = hashlib.sha256(b.canonical(payload)).hexdigest()
            with self.assertRaises(ValueError):
                b.decode(b.canonical(dict(payload=payload, sha256=checksum)))

    def test_invalid_with_recomputed_checksum(self):
        for table, index, values in [
            ("attempts", 0, {"stage":False}), ("attempts", 0, {"skill":"unknown"}),
            ("attempts", 1, {"due":"2027-02-29"}), ("attempts", 1, {"stage":4}),
            ("attempts", 2, {"correction":""}), ("attempts", 0, {"response":"\x00"}),
            ("attempts", 0, {"profile":"other"}), ("judgements", 0, {"state":"M5"}),
            ("judgements", 1, {"day":"2027-01-04"}), ("judgements", 0, {"evidence":""}), ("judgements", 1, {"day":"2026-12-31"}),
            ("foundation_cards", 0, {"stage":7}), ("foundation_cards", 0, {"skill":"unknown"})
        ]:
            records = b.snapshot(self.source)
            records[table][index].update(values)
            self.archive.write_bytes(b.encode(records))
            with self.subTest(values=values), self.assertRaises(ValueError):
                b.restore(self.archive, "beta", self.folder)
            self.assertFalse(self.target.exists())
        for table in ("attempts", "foundation_cards"):
            records = b.snapshot(self.source)
            records[table].append(records[table][0])
            with self.assertRaises(ValueError):
                b.decode(b.encode(records))

    def test_no_overwrites_or_redirects(self):
        before = self.source.read_bytes()
        with self.assertRaises(FileExistsError):
            b.restore(self.archive, "alpha", self.folder)
        with self.assertRaises(FileExistsError):
            b.export("alpha", self.archive, self.folder)
        for alias in ("../bad", "", "/other", "bad alias"):
            with self.assertRaises(ValueError):
                b.restore(self.archive, alias, self.folder)
        self.target.symlink_to(self.source)
        with self.assertRaises(ValueError):
            b.restore(self.archive, "beta", self.folder)
        self.assertEqual(before, self.source.read_bytes())

    def test_interruption_and_stale_journal(self):
        before = set(self.folder.iterdir())
        with patch.object(b.os, "link", side_effect=OSError("interrupted")), self.assertRaises(OSError):
            b.restore(self.archive, "beta", self.folder)
        self.assertEqual(before, set(self.folder.iterdir()))
        Path(str(self.target)+"-wal").touch()
        with self.assertRaises(ValueError):
            b.restore(self.archive, "beta", self.folder)
        self.assertFalse(self.target.exists())

    def test_missing_or_damaged_source(self):
        target = self.home / "bad.json"
        with self.assertRaises(ValueError):
            b.export("beta", target, self.folder)
        self.assertFalse(self.target.exists())
        self.target.write_bytes(b"damaged database")
        with self.assertRaises(sqlite3.DatabaseError):
            b.export("beta", target, self.folder)
        self.assertFalse(target.exists())
