from copy import deepcopy
from graphlib import CycleError
import json
from pathlib import Path
import unittest

from learn import TABLES
from proposals.cels005.foundation import GENERAL, GRAPH
from .general import validate


class GeneralUnits(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(Path(__file__).with_name("general.json").read_text(encoding="utf8"))

    def test_complete_matrix(self):
        self.assertEqual(len(GENERAL), 18)
        for strand in ("Literacy","Numeracy","Reasoning"):
            self.assertEqual({u["level"] for u in GENERAL if u["strand"] == strand},
                             {"L01","L02","L03","L04","L05","L06"})
        self.assertEqual(len(TABLES["activities"]), 96)

    def test_answer_keys(self):
        answers = {u["id"]: u["choices"][u["answer"]] for u in GENERAL}
        self.assertEqual(answers, {
            "lit-01":"packs", "lit-02":"The dog goes after the cyclist.",
            "lit-03":"The helper and the person helped swap roles.",
            "num-01":"3 plus 5", "num-02":"Add 2 to reach 10, then add the remaining 3.",
            "num-03":"It rose by 7 because 18 plus 7 is 25.",
            "rea-01":"Jo wins a badge.",
            "rea-02":"Nia is a member, so has a pass and may enter.",
            "rea-03":"No. Visitors might wear badges too.",
            "lit-04":"Sam, send Lee the form before noon.",
            "lit-05":"She could mean Ana or Bea.",
            "lit-06":"The library opens at 10 except on Fridays, when it opens at 12.",
            "num-04":"£6", "num-05":"The fixed fee was treated as hours after division.",
            "num-06":"Three visits, then A", "rea-04":"Sealed, 1.5 kg",
            "rea-05":"A late train with no passengers",
            "rea-06":"Pat might be a trainee, so permission is uncertain."})

    def test_reassessment_bank(self):
        from .variants import BANK, attach
        self.assertEqual(len({v["question"] for u in GENERAL for v in u["variants"]}), 36)
        for strand, keys in {"lit":"021012012012", "num":"102012012012",
                             "rea":"102012201201"}.items():
            actual = "".join(str(v["answer"]) for u in GENERAL if u["id"].startswith(strand)
                             for v in u["variants"])
            self.assertEqual(actual, keys)
        for invalid in ([], BANK["lit-01"][:1], BANK["lit-01"][:1]*2,
                        [("Q","a|b|c",True,"why"), BANK["lit-01"][1]]):
            with self.assertRaises(ValueError):
                attach(GENERAL, {**BANK, "lit-01": invalid})

    def test_dependency_errors(self):
        for invalid in (["unknown"],["rea-01"],[],["lit-01","lit-01"]):
            self.data["units"][1]["before"] = invalid
            with self.assertRaises(ValueError):
                validate(self.data, GRAPH, TABLES)
        self.data["units"][1]["before"] = ["lit-03"]
        with self.assertRaises(CycleError):
            validate(self.data, GRAPH, TABLES)

    def test_malformed_content(self):
        for field, value in (("skill","k-unknown"),("level","L07"),("strand","Other"),
                             ("answer",True),("answer",3),("criterion"," "),
                             ("choices",["same","Same","other"]),("id","num-01")):
            data = deepcopy(self.data)
            data["units"][0][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate(data, GRAPH, TABLES)

    def test_authority(self):
        self.data["status"]="adopted"
        with self.assertRaises(ValueError):
            validate(self.data, GRAPH, TABLES)
