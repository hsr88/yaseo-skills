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
    if prop.startswith("sc-domain:"):
        check(re.fullmatch(r"sc-domain:[A-Za-z0-9.-]+",prop),"Invalid domain property.")
    else:
        check(url(prop) and "?" not in prop and "#" not in prop,"Enter the exact URL-prefix property.")
    endpoint="https://www.googleapis.com/webmasters/v3/sites/"+quote(prop,safe="")+"/searchAnalytics/query"
    dimension=opts.dimension
    check(dimension in ("page","query","country","device","total"),"Unsupported dimension.")
    spans=periods(opts.end,opts.days)
    output=dict(property=prop,dimension=dimension,scope="web / all countries / all devices / final",**spans,
                rows=[],partial=False)
    for period,(a,b) in spans.items():
        for offset in (0,25000):
            body=dict(startDate=a,endDate=b,type="web",dataState="final",rowLimit=25000,
                      startRow=offset,dimensions=[] if dimension=="total" else [dimension])
            page=read(endpoint,body)
            batch=page.get("rows",[])
            for row in batch:
                key="total" if dimension=="total" else text(row["keys"][0])
                if ("@" in key or (dimension=="page" and ("?" in key or "#" in key))):
                    output["partial"]=True
                    continue
                output["rows"].append(dict(period=period,key=key,impressions=row["impressions"],
                                           clicks=row["clicks"],position=row.get("position")))
            if len(batch)<25000:
                break
        else:
            output["partial"]=True
    return output


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--property",required=True)
    cli.add_argument("--end",required=True)
    cli.add_argument("--days",type=int,default=28)
    cli.add_argument("--out",type=Path,required=True)
    cli.add_argument("--dimension",choices=("query","page","country","device","total"),default="page")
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
