"""Download a public page measurement from PageSpeed Insights or CrUX.
Use only when the user has authorized disclosure of this public URL to Google.
Keys are read from the environment, never printed. Python 3.10+.
"""
import argparse
from language import MESSAGES
from ipaddress import ip_address
import json
import os
from pathlib import Path
import socket
from urllib.parse import urlsplit, urlencode
from urllib.request import build_opener, HTTPRedirectHandler, Request
from urllib.error import HTTPError, URLError
from metrics import address, parse, lighthouse, crux

PSI = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"
CRUX = "https://chromeuxreport.googleapis.com/v1/records:queryRecord"
FIELDS = ["largest_contentful_paint", "interaction_to_next_paint", "cumulative_layout_shift"]


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def public_url(url):
    clean = address(url)
    p = urlsplit(url)
    if p.query or p.fragment or p.port or "?" in url or "#" in url or "%" in p.netloc:
        raise ValueError("Use a public URL without parameters, port, identifiers or fragment.")
    host=p.hostname.rstrip(".")
    if "." not in host or host.endswith((".localhost",".internal",".local",".test",".invalid",".example",".lan",".home",".onion")):
        raise ValueError("A public host name is required.")
    records = socket.getaddrinfo(host,None)
    if not records or any(not ip_address(r[4][0]).is_global or ip_address(r[4][0]).is_multicast for r in records):
        raise ValueError("Non-public address.")
    return clean


def obtain(url, device, service, origin=False):
    url = public_url(url)
    if service=="crux":
        key = os.getenv("CRUX_API_KEY")
        if not key:
            raise ValueError("CRUX_API_KEY is missing. Local imports are also supported.")
        scope = "origin" if origin else "url"
        payload={scope:address(url,origin),"formFactor":"PHONE" if device=="mobile" else "DESKTOP","metrics":FIELDS}
        req=Request(CRUX+"?"+urlencode({"key":key}),data=json.dumps(payload).encode(),
                    headers={"Content-Type":"application/json"})
    else:
        if origin:
            raise ValueError("The --origin option requires CrUX.")
        params={"url":url,"strategy":device,"category":"performance"}
        if os.getenv("PSI_API_KEY"):
            params["key"]=os.environ["PSI_API_KEY"]
        req=Request(PSI+"?"+urlencode(params))
    with build_opener(NoRedirect()).open(req, timeout=100) as resp:
        body=resp.read(64*1024*1024+1)
    if len(body)>64*1024*1024:
        raise ValueError("Response exceeds the size limit.")
    data=json.loads(body)
    if "error" in data:
        raise ValueError("The API returned an error.")
    result=crux(data) if service=="crux" else lighthouse(data)
    if result["device"] not in (device,"unknown"):
        raise ValueError("The response uses a different device profile. Comparison stopped.")
    result["device"]=device
    result["query_removed"]=bool(urlsplit(result["url"]).query)
    result["url"]=address(result["url"])
    if result.get("field") and result["field"].get("inp_ms") is None:
        # All three were explicitly requested, unlike a partial user export.
        result["field"]["inp_insufficient"]=True
        result["notes"]=[x for x in result.get("notes",[]) if x not in MESSAGES["psi_partial"]]
        result["notes"].append(MESSAGES["api_inp"][0])
    if service=="psi" and result.get("field") is None:
        result.setdefault("notes",[]).append(MESSAGES["api_field"][0])
    parse(result)
    return result


def save(data,path):
    with path.open("x",encoding="utf-8") as f:
        json.dump(data,f,ensure_ascii=False,indent=2,allow_nan=False)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("url")
    cli.add_argument("--service",choices=["psi","crux"],default="psi")
    cli.add_argument("--device",choices=["mobile","desktop"],default="mobile")
    cli.add_argument("--origin",action="store_true")
    cli.add_argument("--out",type=Path,required=True)
    opt=cli.parse_args()
    if opt.out.exists():
        cli.error("Choose a new file name.")
    try:
        save(obtain(opt.url,opt.device,opt.service,opt.origin),opt.out)
        print(opt.out)
    except HTTPError as exc:
        msg={404:"no record for this sample",429:"rate limit reached",403:"access denied"}.get(exc.code,"measurement unavailable")
        cli.error(f"HTTP {exc.code} — {msg}. Keep missing values unknown.")
    except (OSError,URLError):
        cli.error("Network or file write unavailable. Use local JSON.")
    except (KeyError,AttributeError,TypeError,ValueError,RecursionError,OverflowError) as exc:
        cli.error(str(exc) if type(exc) is ValueError else "Invalid service response.")
