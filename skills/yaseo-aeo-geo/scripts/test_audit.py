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

    def test_denominators(self):
        d=sample()
        r=result(d)["records"][0]
        self.assertEqual((r["answer_rate"],r["mention_rate"],r["citation_rate"]),(.666667,.5,.5))

    def test_separate(self):
        d=sample()
        self.assertTrue({"split","err","none"}<=codes(d))

    def test_unknown(self):
        d=sample()
        d["observations"][1].pop("citations")
        self.assertIn("absent",codes(d))
        self.assertEqual(result(d)["records"][0]["citation_lists"],1)

    def test_spoof(self):
        d=sample()
        d["observations"][1]["citations"]=["https://peak.example.other.example/a","https://fakepeak.example/"]
        self.assertIn("citation",codes(d))

    def test_empty(self):
        d=sample()
        d["observations"]=d["observations"][2:]
        self.assertIsNone(result(d)["records"][0]["mention_rate"])

    def test_duplicates(self):
        d=sample()
        d["observations"].append(d["observations"][0])
        self.assertTrue(invalid(d))

    def test_word(self):
        d=sample()
        d["observations"][0]["answer"]="Green Peaking"
        self.assertIn("mention",codes(d))

    def test_accuracy(self):
        d=sample()
        d["observations"][0]["accuracy"]="incorrect"
        self.assertIn("facts",codes(d))

    def test_locales(self):
        d=sample()
        d["observations"][0]["locale"]="pl"
        self.assertEqual(len(result(d)["records"]),2)


if __name__=="__main__":
    unittest.main()
