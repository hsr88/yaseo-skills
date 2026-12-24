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

    def test_candidate(self):
        d=sample()
        self.assertTrue({"refresh","weak"}<=codes(d))

    def test_missing(self):
        d=sample()
        d["queries"][0].pop("candidate")
        self.assertIn("absent",codes(d))

    def test_unchecked(self):
        d=sample()
        d["queries"][0]["checked"]=False
        self.assertIn("unknown",codes(d))

    def test_exclude(self):
        d=sample()
        d["queries"][0]["competitor_brand"]=True
        self.assertIn("exclude",codes(d))
        self.assertNotIn("refresh",codes(d))

    def test_depth(self):
        d=sample()
        d["depth"]=3
        self.assertTrue(invalid(d))

    def test_snapshots(self):
        d=sample()
        d["queries"][1]["market"]="PL"
        self.assertTrue(invalid(d))

    def test_best(self):
        d=sample()
        d["queries"][1]["results"].append({"url":"https://site.example/x","rank":1})
        self.assertIn("defend",codes(d))

    def test_host(self):
        d=sample()
        d["queries"][0]["candidate"]="https://site.example.evil.example/"
        self.assertTrue(invalid(d))

    def test_noguess(self):
        d=sample()
        self.assertIsNone(result(d)["records"][0]["volume"])


if __name__=="__main__":
    unittest.main()
