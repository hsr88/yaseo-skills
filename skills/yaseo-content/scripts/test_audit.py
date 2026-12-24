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

    def test_decay(self):
        d=sample()
        self.assertTrue({"update","pair","value"}<=codes(d))

    def test_ratio(self):
        d=sample()
        x=next(x for x in result(d)["findings"] if x["code"]=="pair")
        self.assertEqual(x["evidence"]["weighted_overlap"],.8235)

    def test_different(self):
        d=sample()
        d["pages"][1]["intent"]="Buy a ticket"
        self.assertIn("split",codes(d))
        self.assertNotIn("pair",codes(d))

    def test_season(self):
        d=sample()
        d["pages"][0]["seasonal"]=True
        self.assertNotIn("update",codes(d))

    def test_fresh(self):
        d=sample()
        d["pages"][0]["published"]="2026-10-01"
        self.assertIn("new",codes(d))

    def test_protect(self):
        d=sample()
        d["pages"][0].update(before_clicks=0,after_clicks=0)
        self.assertTrue({"quiet","value"}<=codes(d))

    def test_missing(self):
        d=sample()
        d["pages"][0].pop("before_clicks")
        self.assertIn("unknown",codes(d))

    def test_duplicates(self):
        d=sample()
        d["pages"][0]["queries"].append(dict(query="Hill PATH",impressions=2))
        self.assertTrue(invalid(d))

    def test_small(self):
        d=sample()
        d["pages"][0].update(before_clicks=3,after_clicks=1)
        self.assertNotIn("update",codes(d))


if __name__=="__main__":
    unittest.main()
