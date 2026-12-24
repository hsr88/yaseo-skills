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

    def test_disappeared(self):
        d=sample()
        self.assertTrue({"extra","lost"}<=codes(d))

    def test_ratio(self):
        d=sample()
        d["rows"][1]["events"]=1120
        self.assertEqual(result(d)["records"][0]["after"]["events_per_session"],2)

    def test_definitions(self):
        d=sample()
        d["definition_stable"]=False
        self.assertNotIn("lost",codes(d))

    def test_threshold(self):
        d=sample()
        d["limitations"]=["thresholded"]
        self.assertNotIn("events_delta",result(d)["records"][0])

    def test_engagement(self):
        d=sample()
        d["rows"][0]["engaged"]=551
        self.assertTrue(invalid(d))

    def test_no_query(self):
        d=sample()
        d["rows"][0]["page"]="/?id=private"
        self.assertTrue(invalid(d))

    def test_mixed(self):
        d=sample()
        d["rows"][0]["channel"]="Direct"
        self.assertIn("pair",codes(d))
        self.assertNotIn("lost",codes(d))

    def test_stage(self):
        d=sample()
        d["checks"][0]["observed"]=0
        self.assertIn("missing",codes(d))

    def test_zero(self):
        d=sample()
        d["rows"][0].update(sessions=0,engaged=0)
        self.assertIn("denominator",codes(d))


if __name__=="__main__":
    unittest.main()
