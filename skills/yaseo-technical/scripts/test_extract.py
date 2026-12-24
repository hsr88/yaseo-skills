import unittest
from extract import extract


class Extraction(unittest.TestCase):
    def test_document(self):
        src="""<html lang="en"><head><title>Quick &amp; Easy</title>
        <base href="/docs/"><link rel="canonical" href="a">
        <link rel="alternate" hreflang="pl" href="/pl/">
        <meta name="Googlebot" content="noindex"></head><body>
        <a href="x">Hello</a><script>hidden</script></body></html>"""
        v=extract("https://site.example/",src)
        self.assertEqual(v["title"],"Quick & Easy")
        self.assertEqual(v["links"],["https://site.example/docs/x"])
        self.assertEqual(v["canonical"],["https://site.example/docs/a"])
        self.assertEqual(v["alternates"],[{"lang":"pl","href":"/pl/"}])
        self.assertEqual(v["robots"],"noindex")
        self.assertEqual(v["text_chars"],5)

    def test_template(self):
        v=extract("https://x.example/",'<head><template><link rel="canonical" href="/a"></template></head>')
        self.assertEqual(v["canonical"],[])

    def test_ignore_non_http(self):
        v=extract("https://x.example/",'<body><a href="mailto:test@example.com">Write</a></body>')
        self.assertEqual(v["links"],[])
