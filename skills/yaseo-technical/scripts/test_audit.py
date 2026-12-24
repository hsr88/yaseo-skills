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

    def test_bad_pair(self):
        d=sample()
        self.assertTrue({"hidden","broken","sitemap","js_only"}<=codes(d))

    def test_route(self):
        d=sample()
        d["pages"][1]["location"]=d["start"]+"old"
        self.assertIn("cycle",codes(d))

    def test_coverage(self):
        d=sample()
        d["pages"][0]["links"]=[]
        self.assertIn("unlinked",codes(d))
        d["complete_links"]=False
        self.assertNotIn("unlinked",codes(d))

    def test_missing(self):
        d=sample()
        d["pages"][1].pop("location")
        self.assertIn("location",codes(d))

    def test_canonical(self):
        d=sample()
        d["pages"][0]["canonical"]=[d["start"]+"item"]
        self.assertIn("canonical_target",codes(d))

    def test_render(self):
        d=sample()
        d["pages"][2]["rendered"]["canonical"]=[d["start"]]
        self.assertIn("js_canonical",codes(d))

    def test_conflict(self):
        d=sample()
        d["pages"][2]["canonical"].append(d["start"])
        self.assertIn("multiple",codes(d))

    def test_known_only(self):
        d=sample()
        self.assertNotIn("unlinked",codes(d))
        self.assertIsNone(result(d)["records"][0]["noindex"])


if __name__=="__main__":
    unittest.main()
