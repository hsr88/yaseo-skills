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

    def test_return_link(self):
        d=sample()
        self.assertIn("return",codes(d))

    def test_complete(self):
        d=sample()
        d["pages"][1]["alternates"]+=d["pages"][0]["alternates"][:1]
        self.assertEqual(codes(d),set())

    def test_bad_region(self):
        d=sample()
        d["pages"][0]["alternates"][1]["lang"]="en-UK"
        self.assertIn("code",codes(d))

    def test_script(self):
        d=sample()
        from audit import locale
        self.assertTrue(locale("zh-Hant-TW"))
        self.assertFalse(locale("pt-XYZ"))

    def test_relative(self):
        d=sample()
        d["pages"][0]["alternates"][1]["href"]="/path"
        self.assertIn("absolute",codes(d))

    def test_xdefault(self):
        d=sample()
        d["pages"][0]["alternates"].append(dict(lang="x-default",href=d["pages"][0]["url"]))
        self.assertNotIn("code",codes(d))

    def test_cross(self):
        d=sample()
        d["pages"][1]["cluster"]="item-2"
        self.assertIn("intent",codes(d))

    def test_self_tag(self):
        d=sample()
        d["pages"][1]["alternates"]=[]
        self.assertIn("self",codes(d))

    def test_unknown(self):
        d=sample()
        d["pages"].pop()
        self.assertIn("external",codes(d))
        self.assertNotIn("return",codes(d))


if __name__=="__main__":
    unittest.main()
