"""Read existing aggregate reports with an already authorized Google access token."""
from datetime import date, timedelta
from pathlib import Path
import argparse
import json
import os
import re
from urllib.parse import quote
from urllib.request import build_opener, HTTPRedirectHandler, Request
from urllib.error import HTTPError

from core import check, day, number, text, url


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def request(endpoint, body):
    token=os.environ.get("YASEO_GOOGLE_ACCESS_TOKEN")
    check(token,"No preconfigured token. Use an existing connection or an export.")
    req=Request(endpoint,data=json.dumps(body).encode("utf-8"),
                headers={"Authorization":"Bearer "+token,"Content-Type":"application/json"})
    with build_opener(NoRedirect()).open(req, timeout=60) as response:
        blob=response.read(32*1024*1024+1)
    check(len(blob)<=32*1024*1024,"Split the request into smaller intervals.")
    result=json.loads(blob)
    check(isinstance(result,dict) and "error" not in result,"Google did not return a report.")
    return result


def periods(end, days):
    stop=day(end)
    check(1<=days<=365 and stop<date.today(),"Specify a completed date and 1–365 days.")
    start=stop-timedelta(days=days-1)
    return dict(before=[(start-timedelta(days=days)).isoformat(),(start-timedelta(days=1)).isoformat()],
                after=[start.isoformat(),stop.isoformat()])


def collect(opts, read=request):
    prop=text(opts.property)
    check(re.fullmatch(r"[1-9][0-9]*",prop),"Use the verified numeric GA4 property ID.")
    endpoint=f"https://analyticsdata.googleapis.com/v1beta/properties/{prop}:runReport"
    spans=periods(opts.end,opts.days)
    result=dict(property=prop,timezone="",definition_stable=False,rows=[],**spans)
    problems=set()
    dims=["landingPage","sessionDefaultChannelGroup"]
    mets=["sessions","engagedSessions","keyEvents"]
    for period,(a,b) in spans.items():
        for offset in range(0,50000,10000):
            body=dict(dateRanges=[dict(startDate=a,endDate=b)],limit="10000",offset=str(offset),
                      dimensions=[dict(name=k) for k in dims],metrics=[dict(name=k) for k in mets],
                      orderBys=[dict(dimension=dict(dimensionName=k)) for k in dims])
            page=read(endpoint,body)
            check([d["name"] for d in page["dimensionHeaders"]]==dims and
                  [m["name"] for m in page["metricHeaders"]]==mets,"Unexpected columns.")
            meta=page.get("metadata",{})
            zone=meta.get("timeZone")
            if zone:
                check(not result["timezone"] or result["timezone"]==zone,"Timezone mismatch.")
                result["timezone"]=zone
            for key in ("subjectToThresholding","dataLossFromOtherRow","samplingMetadatas","schemaRestrictionResponse"):
                if meta.get(key):
                    problems.add(key)
            batch=page.get("rows",[])
            for row in batch:
                path,channel=[v["value"] or "(not set)" for v in row["dimensionValues"]]
                if any(c in path for c in ("@","?","#")):
                    problems.add("omitted_path")
                    continue
                ses,eng,evt=[number(v["value"]) for v in row["metricValues"]]
                result["rows"].append(dict(period=period,page=path,channel=channel,sessions=ses,engaged=eng,events=evt))
            count=number(page.get("rowCount",0),integer=True)
            if offset+len(batch)>=count:
                break
            if len(batch)<10000:
                problems.add("partial")
                break
        else:
            problems.add("partial")
    if not result["timezone"]:
        problems.add("unknown_timezone")
        result["timezone"]="unknown"
    result["limitations"]=sorted(problems)
    return result


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--property",required=True)
    cli.add_argument("--end",required=True)
    cli.add_argument("--days",type=int,default=28)
    cli.add_argument("--out",type=Path,required=True)

    opts=cli.parse_args()
    if opts.out.exists():
        cli.error("Use a new file.")
    try:
        data=collect(opts)
        check(data["rows"],"No report rows. Check dates, permissions and property.")
        encoded=json.dumps(data,ensure_ascii=False,allow_nan=False,indent=2)
        with opts.out.open("x",encoding="utf-8") as file:
            file.write(encoded)
        print(opts.out)
    except HTTPError as exc:
        cli.error(f"Google returned HTTP {exc.code}. Check access, quota and request scope.")
    except (ValueError,TypeError,KeyError,IndexError,AttributeError,OSError,OverflowError,RecursionError) as exc:
        cli.error("Could not read the report. Check the existing connection, fields, dates, path and permissions.")
