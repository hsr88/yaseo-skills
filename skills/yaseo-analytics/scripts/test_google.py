"""Mocked transport, no credentials required."""
import unittest
from types import SimpleNamespace
from google_read import collect, periods
from audit import audit


class GoogleRead(unittest.TestCase):
    def test_calendar(self):
        periods2=periods("2024-03-01",2)
        self.assertEqual(periods2["before"],["2024-02-27","2024-02-28"])
        self.assertEqual(periods2["after"][0],"2024-02-29")

    def test_invalid_property(self):
        with self.assertRaises(ValueError):
            collect(SimpleNamespace(property="bad/auth?x",dimension="query",end="2024-03-01",days=7),
                    lambda *args: self.fail("Unexpected request"))

    def test_offline(self):
        calls=[]
        def fake(endpoint,body):
            calls.append((endpoint,body))
            return dict(dimensionHeaders=[dict(name=k) for k in ("landingPage","sessionDefaultChannelGroup")],
                        metricHeaders=[dict(name=k) for k in ("sessions","engagedSessions","keyEvents")],
                        metadata={"timeZone":"Europe/Warsaw","subjectToThresholding":True},rowCount=1,
                        rows=[dict(dimensionValues=[{"value":"/"},{"value":"Organic Search"}],
                                   metricValues=[{"value":v} for v in ["100","44","30"]])])
        data=collect(SimpleNamespace(property="1234",dimension="query",days=7,end="2024-02-15"),fake)
        self.assertEqual(len(calls),2)
        self.assertEqual(len(data["rows"]),2)
        self.assertTrue(audit(data)["records"])
        self.assertEqual(calls[0][1]["dateRanges"][0]["startDate"],"2024-02-02")
        self.assertTrue(calls[0][0].startswith("https://analyticsdata.googleapis.com/v1beta/properties/1234:runReport"))
        self.assertIn("subjectToThresholding",data["limitations"])
