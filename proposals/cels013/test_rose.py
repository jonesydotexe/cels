import json
from copy import deepcopy
import unittest
from .lesson import LESSON, ROOTS, lesson


class Rose(unittest.TestCase):
    def test_order(self):
        expected = "be not to or i you it is".split()
        for n in (1, 2, 4, 8):
            roots = [item["root"] for item in LESSON if item["root"]["stage"] <= n]
            self.assertEqual([r["word"] for r in roots], expected[:n])
            self.assertEqual([r["canonical_id"] for r in roots],
                             [f"RV-{i:03d}" for i in range(1,n+1)])

    def test_cues(self):
        self.assertEqual(len({item["cue"] for item in LESSON}), 8)
        for item in LESSON:
            self.assertIn(item["root"]["word"],item["example"].lower().strip(".?").split())
            self.assertNotEqual(item["role"],item["distractor"])
            self.assertEqual(item["cue"].count("___"),1)

    def test_reject_drift(self):
        rows = json.loads(ROOTS.read_text(encoding="utf8"))
        for field, value in (("stage",True),("rank",1.0),("word","become"),
                             ("canonical_id","cels:be"),("experiment",True)):
            data = deepcopy(rows)
            data[0][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                lesson(data)
        for data in (rows[:-1],rows+rows[:1],rows[::-1]):
            with self.assertRaises(ValueError):
                lesson(data)
