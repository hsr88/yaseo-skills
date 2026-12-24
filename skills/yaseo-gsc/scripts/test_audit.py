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

    def test_terms(self):
        d=sample()
        x=result(d)["records"][0]
        self.assertEqual((x["exposure_term"],x["ctr_term"]),(-10,-45))
        self.assertIn("rate",codes(d))

    def test_unmatched(self):
        d=sample()
        self.assertIn("only",codes(d))
        self.assertNotIn("delta_clicks",result(d)["records"][1])

    def test_zero(self):
        d=sample()
        d["rows"][0].update(clicks=0,impressions=0)
        self.assertIn("zero",codes(d))

    def test_reach(self):
        d=sample()
        d["rows"][1]["impressions"]=450
        self.assertIn("reach",codes(d))

    def test_thin(self):
        d=sample()
        d["min_impressions"]=1200
        self.assertIn("thin",codes(d))

    def test_overlap(self):
        d=sample()
        d["after"]=d["before"]
        self.assertTrue(invalid(d))

    def test_duplicate(self):
        d=sample()
        d["rows"].append(d["rows"][0])
        self.assertTrue(invalid(d))

    def test_partial(self):
        d=sample()
        d["partial"]=True
        self.assertIn("limited",codes(d))

    def test_unrounded(self):
        d=sample()
        d["rows"][0].update(clicks=1,impressions=3)
        self.assertEqual(result(d)["records"][0]["exposure_term"],299)


if __name__=="__main__":
    unittest.main()
