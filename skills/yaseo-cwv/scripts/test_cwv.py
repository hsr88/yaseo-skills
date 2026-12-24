"""Offline checks for parsing, comparison, exports and input restrictions."""
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

import audit
from language import Language
import fetch
from metrics import parse, band, num, compare, PHASES
import probe


URL="https://shop.example/p"
def row(**overrides):
    data={"source":"crux","scope":"url","lcp_ms":2500,"inp_ms":200,"cls":0.1}
    data.update(overrides)
    return data


def package(f=None,l=None,dev="mobile",url=URL):
    return dict(yaseo=1,url=url,device=dev,field=f,lab=l)


def runset(*runs,profile="production, cold, viewport A"):
    return {"runs":list(runs),"profile":profile}


def experience():
    return dict(id=URL,metrics={
        "LARGEST_CONTENTFUL_PAINT_MS":{"percentile":2350},
        "INTERACTION_TO_NEXT_PAINT":{"percentile":155},
        "CUMULATIVE_LAYOUT_SHIFT_SCORE":{"percentile":9}})


def crux_record():
    return {"record":{"key":{"url":URL,"formFactor":"PHONE"},
        "collectionPeriod":{"firstDate":{"year":2026,"month":1,"day":1},
                            "lastDate":{"year":2026,"month":1,"day":28}},
        "metrics":{"largest_contentful_paint":{"percentiles":{"p75":1800}},
                   "cumulative_layout_shift":{"percentiles":{"p75":"0.08"}}}}}


class Measurements(unittest.TestCase):
    def test_exact_limits(self):
        for metric,values in (("lcp_ms",[2500,2501,4000,4001]),("inp_ms",[200,201,500,501]),
                              ("cls",[.1,.100001,.25,.250001])):
            self.assertEqual([band(metric,v) for v in values],["good","improve","improve","poor"])
            self.assertEqual(band(metric,None),"missing")

    def test_numbers(self):
        self.assertEqual(num("0"),0)
        for value in (True,False,-1,"NaN","Inf","0,12",{},[],2**2000):
            with self.assertRaises(ValueError):
                num(value)

    def test_all_good_and_zeros(self):
        for f in (row(),row(inp_ms=0,cls=0)):
            self.assertEqual(parse(package(f))["field"]["verdict"],"pass")

    def test_never_infer_missing_inp_from_partial(self):
        for source in ("crux","psi","rum"):
            f=row(inp_ms=None,source=source)
            self.assertEqual(parse(package(f))["field"]["verdict"],"incomplete")
        source=experience()
        del source["metrics"]["INTERACTION_TO_NEXT_PAINT"]
        self.assertFalse(parse(dict(loadingExperience=source))["field"]["inp_exception"])
        self.assertEqual(parse(dict(loadingExperience=source))["device"],"unknown")

    def test_verified_inp_exception(self):
        for s in ("psi","crux"):
            for v,expect in ((.1,"pass"),(.11,"fail"),(None,"incomplete")):
                f=row(inp_ms=None,inp_insufficient=True,cls=v,source=s)
                self.assertEqual(parse(package(f))["field"]["verdict"],expect)
        self.assertEqual(parse(package(row(inp_ms=None,inp_insufficient=True,source="rum")))["field"]["verdict"],"incomplete")

    def test_missing_lcp_or_cls(self):
        for k in ("lcp_ms","cls"):
            self.assertEqual(parse(package(row(**{k:None})))["field"]["verdict"],"incomplete")

    def test_invalid_cohort(self):
        for f in (row(source="gsc"),row(scope="group"),row(statistic="avg"),
                  row(start="2026-03-01",end="2026-02-28"),row(source="fiction")):
            with self.assertRaises(ValueError):
                parse(package(f))

    def test_bad_inputs(self):
        for data in ({"error":{}},package(),dict(yaseo=True,device="mobile",url=URL,field=row()),
                     package(row(),dev="phone"),package(row(),url="file:///private"),
                     package(row(),url="https://account:pw@shop.example/"),
                     package(row(),url="https://shop.example/\x01"),package(row(),url="https://shop.example/a b")):
            with self.assertRaises(ValueError):
                parse(data)

    def test_crux_date_and_decimal(self):
        x=parse(crux_record())
        self.assertEqual((x["device"],x["field"]["end"],x["field"]["values"]["cls"]),("mobile","2026-01-28",.08))
        self.assertEqual(x["field"]["verdict"],"incomplete")

    def test_crux_all_devices(self):
        cr=crux_record()
        cr["record"]["key"]={"origin":"https://shop.example"}
        self.assertEqual((parse(cr)["device"],parse(cr)["field"]["scope"]),("all","origin"))

    def test_psi_units_and_scope(self):
        m=experience()
        self.assertEqual(parse(dict(loadingExperience=m))["field"]["values"]["cls"],.09)
        m["metrics"]["CUMULATIVE_LAYOUT_SHIFT_SCORE"]["percentile"]=.09
        with self.assertRaises(ValueError):
            parse(dict(loadingExperience=m))

    def test_origin_fallback(self):
        for variant in ("origin_fallback","originFallback"):
            m=experience()
            m[variant]=True
            self.assertEqual(parse(dict(loadingExperience=m))["field"]["scope"],"origin")
        m=experience()
        m["id"]="https://shop.example"
        self.assertEqual(parse(dict(id=URL,originLoadingExperience=m))["field"]["scope"],"origin")

    def test_psi_changed_path(self):
        with self.assertRaises(ValueError):
            parse(dict(id=URL+"2",loadingExperience=experience()))

    def test_native_lh(self):
        audits={"total-blocking-time":{"numericValue":830},
                "largest-contentful-paint":{"numericValue":2100},
                "long-tasks":{"details":{"items":[{"duration":219},{"duration":89}]}},
                "lcp-breakdown-insight":{"details":{"items":[{"type":"table","items":[
                {"subpart":k,"duration":v} for k,v in zip(
                ["timeToFirstByte","resourceLoadDelay","resourceLoadDuration","elementRenderDelay"],[150,1050,700,200])]},
                {"type":"node","selector":"img.hero"}]}}}
        x=parse(dict(finalDisplayedUrl=URL,configSettings={"formFactor":"mobile"},audits=audits))
        self.assertIsNone(x["field"])
        self.assertEqual(x["lab"]["stats"]["longest_task_ms"]["median"],219)
        self.assertEqual(x["lab"]["phases_pct"][PHASES[1]],50)
        self.assertIn(["element","img.hero"],x["lab"]["clues"])
        audits["largest-contentful-paint"]["numericValue"]=2400
        self.assertFalse(parse(dict(finalUrl=URL,audits=audits))["lab"]["phases_pct"])

    def test_invalid_runs(self):
        for bad in (runset(), runset({}),runset({"inp_ms":23}),
                    runset({"lcp_ms":1900,"breakdown_ms":[0,0,0,0]}),
                    runset({"lcp_ms":1600,"breakdown_ms":[200,1000,300,88]})):
            with self.assertRaises(ValueError):
                parse(package(l=bad))

    def test_lab_medians_and_counts(self):
        x=parse(package(l=runset({"cls":.05,"tbt_ms":0},{"cls":.08},{"cls":.75})))
        self.assertEqual(x["lab"]["stats"]["cls"],dict(n=3,median=.08,minimum=.05,maximum=.75))
        self.assertEqual(x["lab"]["stats"]["tbt_ms"]["n"],1)
        self.assertNotIn("inp_ms",x["lab"]["stats"])


class Deltas(unittest.TestCase):
    def test_different_devices(self):
        for d in ("unknown","desktop","all"):
            old=parse(package(row(),runset({"cls":.15})))
            new=parse(package(row(),runset({"cls":.2}),dev=d))
            self.assertFalse(compare(old,new)["changes"])

    def test_different_source_scope_group_or_segment(self):
        a=parse(package(row()))
        for f in (row(source="rum"),row(segment="abc"),row(scope="origin"),row(scope="group",group_id="A")):
            self.assertFalse(compare(a,parse(package(f)))["changes"])
        g=row(scope="group",source="gsc",group_id="X")
        self.assertFalse(compare(parse(package(g)),parse(package(g,url="https://other.example/")))["changes"])

    def test_queries_and_paths(self):
        a=parse(package(row()))
        for path in (URL+"?x=1",URL+"/sub",URL.upper()):
            b=parse(package(row(),url=path))
            self.assertFalse(compare(a,b)["changes"])

    def test_bad_profiles(self):
        a=parse(package(l=runset({"lcp_ms":1400})))
        for p in ("","?","lab B"):
            b=parse(package(l=runset({"lcp_ms":800},profile=p)))
            self.assertFalse(compare(a,b)["changes"])

    def test_dates(self):
        a=parse(package(row(start="2026-01-01",end="2026-01-28")))
        b=parse(package(row(start="2026-01-10",end="2026-02-06",lcp_ms=2440)))
        self.assertFalse(compare(b,a)["changes"])
        self.assertFalse(compare(a,a)["changes"])
        self.assertIn("nakładają",str(compare(a,b,Language("pl"))["notes"]))
        self.assertEqual(compare(a,b)["changes"][0]["delta"],-60)

    def test_phase_durations(self):
        def sample(delay):
            return parse(package(l=runset(dict(lcp_ms=1400+delay,breakdown_ms=[200,delay,800,400],element="img.cover"))))
        a,b = sample(1200),sample(300)
        comp=compare(a,b)
        self.assertEqual(comp["phase_deltas"][1]["delta"],-900)
        self.assertEqual(a["lab"]["phases_ms"][PHASES[1]],1200)
        self.assertFalse("phase_deltas" in compare(a,parse(package(l=runset(dict(lcp_ms=900)),dev="desktop"))))

    def test_change_analysis(self):
        a=parse(package(l=runset(*[dict(cls=n) for n in (.05,.06,.07)])))
        b=parse(package(l=runset(*[dict(cls=n) for n in (.19,.2,.17)])))
        b["comparison"]=compare(a,b,Language("pl"))
        c=b["comparison"]["changes"][0]
        self.assertEqual((c["delta"],c["note"]),(.13,"zakresy rozłączne"))
        self.assertIn("wzrost CLS",str(audit.recommend(b,Language("pl"))))

    def test_small_sample(self):
        a=parse(package(l=runset({"lcp_ms":1800})))
        self.assertIn("mała",compare(a,a,Language("pl"))["changes"][0]["note"])

    def test_different_metrics(self):
        a=parse(package(l=runset({"lcp_ms":1800})))
        b=parse(package(l=runset({"tbt_ms":400})))
        comp=compare(a,b)
        self.assertFalse(comp["changes"])
        self.assertTrue(comp["notes"])


class FilesAndTransport(unittest.TestCase):
    def test_report_and_escaping(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"test źródło.json"
            dest=Path(t)/"wydruk nr 1"
            d=package(row(),runset({"tbt_ms":800,"element":"<script>1</script>|[abc](test)"}),url=URL+"?id=SECRET")
            p.write_text(json.dumps(d),encoding="utf-8-sig")
            md=audit.run(p,p,dest,lang="pl")
            self.assertEqual({q.suffix for q in dest.iterdir()},{".md",".json",".html"})
            html=(dest/"report.html").read_text(encoding="utf-8")
            self.assertNotIn("SECRET",html+md)
            self.assertNotIn("<script>",html+md)
            self.assertNotIn("[abc](test)",md)
            self.assertIn("usunięte parametry URL",md)
            self.assertNotIn("## Przed i po",md)
            self.assertEqual(json.loads((dest/"report.json").read_text(encoding="utf-8"))["comparison"]["changes"],[])
            with self.assertRaises(FileExistsError):
                audit.run(p,out=dest)
            with self.assertRaises(FileExistsError):
                fetch.save({},p)

    def test_public_url(self):
        for bad in ("http://localhost/","https://dev.local/p",URL,URL+"?k=1","https://www.google.com/#user"):
            with self.assertRaises(ValueError):
                fetch.public_url(bad)
        with patch("fetch.socket.getaddrinfo",return_value=[(None,None,None,None,("127.0.0.1",443))]):
            with self.assertRaises(ValueError):
                fetch.public_url("https://www.google.com/")

    def test_crux_request(self):
        with patch("fetch.public_url",return_value=URL),patch("fetch.build_opener") as opener,patch.dict(os.environ,{"CRUX_API_KEY":"fixture-key"}):
            opener.return_value.open.return_value=io.BytesIO(json.dumps(crux_record()).encode())
            result=fetch.obtain(URL,"mobile","crux")
            req=opener.return_value.open.call_args.args[0]
            self.assertEqual(json.loads(req.data),dict(url=URL,metrics=fetch.FIELDS,formFactor="PHONE"))
            self.assertNotIn("fixture-key",json.dumps(result))
            self.assertTrue(parse(result)["field"]["inp_exception"])

    def test_crux_without_key(self):
        with patch("fetch.public_url",return_value=URL),patch.dict(os.environ,{},clear=True):
            with self.assertRaises(ValueError):
                fetch.obtain(URL,"mobile","crux")

    def test_psi_request(self):
        with patch("fetch.public_url",return_value=URL),patch("fetch.build_opener") as opener:
            opener.return_value.open.return_value=io.BytesIO(json.dumps(dict(loadingExperience=experience())).encode())
            d=fetch.obtain(URL,"desktop","psi")
            req=opener.return_value.open.call_args.args[0]
            self.assertEqual(parse_qs(urlsplit(req.full_url).query)["strategy"],["desktop"])
            self.assertEqual(d["device"],"desktop")
            self.assertEqual(parse(d)["field"]["verdict"],"pass")

    def test_probe_workflow_with_simulated_browser(self):
        import sys
        from types import SimpleNamespace
        from unittest.mock import MagicMock
        module=MagicMock()
        pw=module.sync_playwright.return_value.__enter__.return_value
        browser=pw.chromium.launch.return_value
        browser.version="example"
        ctx=browser.new_context.return_value
        page=ctx.new_page.return_value
        url="http://localhost:3000/"
        ctx.pages=[page]
        page.goto.return_value.status=200
        page.url=url
        page.evaluate.return_value=dict(lcp_ms=1900,cls=0,unexpected="do not retain",element="h1")
        options=SimpleNamespace(click=None,url=url,runs=3,device="mobile",wait_ms=1200)
        with patch.dict(sys.modules,{"playwright":MagicMock(),"playwright.sync_api":module}):
            d=probe.capture(options)
        self.assertEqual(parse(d)["lab"]["stats"]["lcp_ms"]["n"],3)
        self.assertNotIn("unexpected",json.dumps(d))
        self.assertEqual(ctx.close.call_count,3)
        browser.close.assert_called_once()
        route=ctx.route.call_args.args[1]
        for method,url,same in (("GET",url,True),("POST",url,False),("GET",URL,False)):
            req=MagicMock()
            req.request.url=url
            req.request.method=method
            route(req)
            self.assertEqual(req.continue_.called,same)
            self.assertEqual(req.abort.called,not same)

    def test_psi_lab_only(self):
        with patch("fetch.public_url",return_value=URL),patch("fetch.build_opener") as opener:
            data={"lighthouseResult":{"finalUrl":URL,"configSettings":{"formFactor":"mobile"},
                  "audits":{"largest-contentful-paint":{"numericValue":2300}}}}
            opener.return_value.open.return_value=io.BytesIO(json.dumps(data).encode())
            result=fetch.obtain(URL,"mobile","psi")
            self.assertIsNone(parse(result)["field"])
            self.assertIn("no CrUX data",str(result["notes"]))
            self.assertIn("bez danych CrUX",Language("pl").source_note(result["notes"][0]))
            opener.return_value.open.return_value=io.BytesIO(json.dumps(data).encode())
            with self.assertRaises(ValueError):
                fetch.obtain(URL,"desktop","psi")

    def test_local_preview(self):
        self.assertEqual(probe.preview("http://localhost:3000"),"http://localhost:3000/")
        for u in (URL,"http://127.0.0.1/?secret=x","http://localhost.evil.net/"):
            with self.assertRaises(ValueError):
                probe.preview(u)
        for s in ("form input","button","*[type=submit]","#a, #b"):
            with self.assertRaises(ValueError):
                probe.check_button(s)
        probe.check_button("#info")

if __name__=="__main__":
    unittest.main()
