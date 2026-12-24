"""Regression checks with synthetic input only."""
from pathlib import Path
import json
import tempfile
import unittest
from core import Report, analyze, load, pack, render
from audit import audit, RULES, TITLE


def sample():
    return load(Path(__file__).resolve().parents[1]/"references"/"example.json")


def result(d):
    return analyze(d,audit,RULES,TITLE)


def codes(d):
    return {f["code"] for f in result(d)["findings"]}


def invalid(data):
    try:
        result(data)
    except (ValueError,TypeError,KeyError):
        return True
    return False


class Checks(unittest.TestCase):
    def test_empty(self):
        self.assertTrue(invalid({}))

    def test_repeatable(self):
        self.assertEqual(result(sample()),result(sample()))
        json.dumps(result(sample()),allow_nan=False)

    def test_two_languages(self):
        a,b=result(sample()),result(sample())
        en,eh=render(a,RULES,"en-US")
        pl,ph=render(b,RULES,"pl-PL")
        self.assertNotEqual(en,pl)
        self.assertIn('lang="pl-PL"',ph)
        self.assertIn('lang="en-US"',eh)
        self.assertEqual(a["records"],b["records"])

    def test_localized_brief(self):
        a=result(sample())
        bundle=pack(a,RULES,"fr")
        bundle["decision"]="À vérifier <script>alert(1)</script>"
        md,web=render(a,RULES,"fr",bundle)
        self.assertIn("À vérifier",md)
        self.assertNotIn("<script>",web)
        with self.assertRaises(ValueError):
            render(a,RULES,"de",bundle)
        with self.assertRaises(ValueError):
            render(a,RULES,'en" onclick="x')

    def test_missing_translation(self):
        with self.assertRaises(ValueError):
            render(result(sample()),RULES,"ja")

    def test_slot(self):
        d=sample()
        self.assertIn("similar",codes(d))
        self.assertEqual(result(d)["summary"]["pilot_candidates"],1)

    def test_zero(self):
        d=sample()
        self.assertNotIn("fields",result(d)["records"][0]["reasons"])

    def test_collision(self):
        d=sample()
        d["pages"][2]["url"]=d["pages"][0]["url"]
        self.assertIn("collision",codes(d))

    def test_blank(self):
        d=sample()
        d["pages"][2]["fields"]["parking"]=" "
        self.assertIn("fields",result(d)["records"][2]["reasons"])

    def test_date(self):
        d=sample()
        d["pages"][2]["verified"]="2027-01-01"
        self.assertTrue(invalid(d))

    def test_expired(self):
        d=sample()
        d["max_age_days"]=0
        self.assertIn("stale",codes(d))

    def test_no_source(self):
        d=sample()
        d["pages"][2].pop("source")
        self.assertIn("source",codes(d))

    def test_utility(self):
        d=sample()
        d["pages"][2]["useful"]=False
        self.assertEqual(result(d)["summary"]["pilot_candidates"],0)

    def test_mask(self):
        d=sample()
        d["pages"][2]["body"]="{{city}} guide"
        self.assertIn("placeholder",codes(d))

    def test_task(self):
        d=sample()
        d["pages"][2]["task"]=d["pages"][1]["task"]
        self.assertIn("intent",codes(d))


if __name__=="__main__":
    unittest.main()
