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

    def test_exposure(self):
        d=sample()
        self.assertIn("privacy",codes(d))
        self.assertNotIn("202 555",str(result(d)))

    def test_comparison(self):
        d=sample()
        self.assertIn("conflict",codes(d))
        self.assertIn("down",codes(d))

    def test_formatting(self):
        d=sample()
        d["locations"][0]["sources"][0]["phone"]="0012025550133"
        self.assertNotIn("conflict",codes(d))

    def test_unknown(self):
        d=sample()
        d["locations"][0]["sources"][0].pop("phone")
        self.assertIn("unknown",codes(d))

    def test_private(self):
        d=sample()
        d["locations"][0]["verified"]["address"]="private"
        self.assertTrue(invalid(d))

    def test_online(self):
        d=sample()
        d["locations"][0]["type"]="online"
        self.assertIn("eligibility",codes(d))

    def test_shared(self):
        d=sample()
        import copy
        x=copy.deepcopy(d["locations"][0])
        x["id"]="branch-b"
        d["locations"].append(x)
        self.assertIn("shared",codes(d))

    def test_baseline(self):
        d=sample()
        self.assertIsNone(result(d)["records"][-1]["change"])

    def test_hours(self):
        d=sample()
        p=d["locations"][0]
        p["verified"]["hours"]={"mo":"closed"}
        p["sources"][0]["hours"]={"mo":"open"}
        self.assertTrue(invalid(d))


if __name__=="__main__":
    unittest.main()
