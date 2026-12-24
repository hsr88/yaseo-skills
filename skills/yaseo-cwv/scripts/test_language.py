"""Offline language selection, formatting and report integrity checks."""
import json
from pathlib import Path
import tempfile
import unittest

import audit
from language import Language, MESSAGES, placeholders


class ReportLanguages(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.data = self.root / "source.json"
        self.data.write_text(json.dumps({
            "yaseo": 1, "url": "https://example.test/produkt", "device": "mobile",
            "field": {"scope":"url","source":"crux","cls":0.11,"lcp_ms":2800,"inp_ms":170},
            "lab": {"profile":"A","runs":[{"lcp_ms":2100,"breakdown_ms":[400,250,950,500],
                      "element":"img.główne","cls":0.04}]}
        }), encoding="utf-8")

    def render(self, name, **options):
        dest=self.root/name
        text=audit.run(self.data,out=dest,**options)
        self.assertEqual(text,(dest/"report.md").read_text(encoding="utf-8"))
        return text,(dest/"report.html").read_text(encoding="utf-8"),json.loads((dest/"report.json").read_text(encoding="utf-8"))

    def test_english_fallback(self):
        md,web,d = self.render("default")
        self.assertIn("Thresholds not met",md)
        self.assertIn('lang="en"',web)
        self.assertIn("Resource load delay",web)
        self.assertIn("0.11",md)
        self.assertEqual(d["language"],"en")

    def test_polish_and_english_consistency(self):
        md,web,p = self.render("polish",lang="pl-PL")
        en_md,en_web,e = self.render("english",lang="en-GB")
        self.assertIn("Progi niespełnione",md)
        self.assertIn("0,11",web)
        self.assertIn('lang="pl-PL"',web)
        self.assertIn('lang="en-GB"',en_web)
        self.assertNotEqual(p["actions"],e["actions"])
        for key in ("url","field","lab","device"):
            self.assertEqual(p[key],e[key])
        for doc in (md,web,en_md,en_web):
            self.assertIn("img.główne",doc)
            self.assertIn("https://example.test/produkt",doc)

    def test_template_is_scoped_and_excludes_measurements(self):
        path=self.root/"template.json"
        audit.run(self.data,lang="es",template=path)
        source=path.read_text(encoding="utf-8")
        self.assertNotIn("example.test",source)
        self.assertNotIn("img.",source)
        self.assertNotIn("2800",source)
        self.assertIn("{n}",source)
        self.assertNotIn("mismatch_device",source)
        with self.assertRaises(FileExistsError):
            audit.run(self.data,lang="es",template=path)

    def test_custom_labels_and_escaping(self):
        # A partial translation fixture checks the override path independently of translation quality.
        path=self.root/"custom.json"
        audit.run(self.data,lang="es-MX",template=path)
        item=json.loads(path.read_text(encoding="utf-8"))
        item["strings"]["fail"]="No se cumplen los umbrales"
        item["strings"]["actions"]="Comprobaciones <script>"
        item["strings"]["shares"]="Muestras {n}"
        item["decimal"]="."
        path.write_text(json.dumps(item),encoding="utf-8")
        md,web,data=self.render("client",lang="es-MX",translations=path)
        self.assertIn("Muestras 1",md)
        self.assertIn('lang="es-MX"',web)
        self.assertIn("No se cumplen los umbrales",web)
        self.assertIn("0.11",web)
        self.assertIn("&lt;script&gt;",web)
        self.assertNotIn("<script>",web)
        self.assertEqual(data["language"],"es-MX")

    def test_untranslated_language_does_not_mislabel_files(self):
        with self.assertRaises(ValueError):
            self.render("de",lang="de")
        self.assertFalse((self.root/"de").exists())
        with self.assertRaises(ValueError):
            Language("es", {"lang":"it","strings":{}})
        with self.assertRaises(ValueError):
            Language("de",{"lang":"de","strings":{}})("good")

    def test_validate_locale_and_placeholders(self):
        for tag in ('fr" onclick="x', "../de", "en/de", "", "pl\n", "a"):
            with self.assertRaises(ValueError):
                Language(tag)
        for value in ("Próba", "{n.__class__}", "{n:>1000}", "{n} {n}", "{n}\n"):
            with self.assertRaises(ValueError):
                Language("de", {"lang":"de","strings":{"shares":value}})
        for key,(en,pl) in MESSAGES.items():
            self.assertEqual(placeholders(en),placeholders(pl),key)

    def test_bidi_and_source_notes(self):
        self.assertTrue(Language("ar-EG").rtl)
        self.assertFalse(Language("ja").rtl)
        self.assertEqual(Language("pl").source_note("Raw project note"),"Raw project note")
        self.assertEqual(Language("en").source_note(MESSAGES["api_field"][1]),MESSAGES["api_field"][0])
        self.assertIn("42", Language("pl").source_note(MESSAGES["blocked"][0].format(n=42)))

    def test_switches_do_not_leak_between_runs(self):
        first=self.render("pl1",lang="pl")
        middle=self.render("en")
        last=self.render("pl2",lang="pl")
        self.assertEqual(first,last)
        self.assertIn("What to check first",middle[0])
        self.assertIn("Co sprawdzić w pierwszej kolejności",last[0])


if __name__=="__main__":
    unittest.main()
