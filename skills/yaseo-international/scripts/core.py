"""Shared interface bundled with each independent yaSEO tool. Python 3.10+, standard library."""
import argparse
import html
import json
import math
from datetime import date
from pathlib import Path
import re
import sys
import unicodedata
from urllib.parse import urlsplit, urlunsplit


def check(ok, message):
    if not ok:
        raise ValueError(message)


def text(value, field="value"):
    check(isinstance(value, str) and value.strip() and len(value)<=10000, f"Expected non-empty text in {field}.")
    return value.strip()


def norm(value):
    return " ".join(unicodedata.normalize("NFKC", text(value)).casefold().split())


def number(value, field="value", *, integer=False, minimum=0):
    check(not isinstance(value, bool) and isinstance(value, (str, int, float)), f"Invalid {field}.")
    n=float(value)
    check(math.isfinite(n) and n>=minimum and (not integer or n.is_integer()), f"Invalid {field}.")
    return int(n) if integer else n


def flag(value):
    check(type(value) is bool, "Use a JSON boolean for flags.")
    return value


def choice(value, options):
    check(value in options, "Expected one of " + ", ".join(options))
    return value


def rows(obj, key, *, optional=False, limit=50000):
    arr=obj.get(key,[]) if optional else obj[key]
    check(isinstance(arr,list) and (optional or arr) and len(arr)<=limit and all(isinstance(v,dict) for v in arr),
          f"Expected {'up to' if optional else '1 to'} {limit} records in {key}.")
    return arr


def strings(value):
    check(isinstance(value,list),"Expected a list of strings.")
    return [text(x) for x in value]


def url(raw):
    s=text(raw,"url")
    check(not any(c.isspace() or ord(c)<32 or c in '\\<>"' for c in s),"Invalid URL.")
    u=urlsplit(s)
    check(u.scheme in ("http","https") and u.hostname and u.username is None and u.port!=0,"Use an absolute HTTP(S) URL without credentials.")
    check(not re.search(r"(?i)(?:^|&)(?:token|key|password|email|code|access_token|session|signature)=",u.query),
          "Redact credentials and personal parameters before analysis.")
    return urlunsplit((u.scheme,u.netloc.lower(),u.path or "/",u.query,""))


def day(raw):
    return date.fromisoformat(text(raw,"ISO date"))


def windows(data):
    spans=[]
    for name in ("before","after"):
        pair=data[name]
        check(isinstance(pair,list) and len(pair)==2, f"{name} must be [start, end].")
        a,b=map(day,pair)
        check(a<=b,"Reversed date range.")
        spans.append((a,b))
    (a,b),(c,d)=spans
    check(b<c,"Date windows overlap or are out of order.")
    check(b-a==d-c,"Date windows must have the same length.")
    return (b-a).days+1


def ratio(a,b):
    return round(a/b,6) if b else None


def load(path):
    check(path.stat().st_size<=64*1024*1024,"Split this file into inputs below 64 MiB.")
    obj=json.loads(path.read_text(encoding="utf-8-sig"),parse_constant=lambda _:None)
    check(isinstance(obj,dict),"Expected a JSON object.")
    return obj


class Report:
    def __init__(self):
        self.items=[]
        self.table=[]

    def add(self, code, subject, **evidence):
        self.items.append(dict(code=code,subject=str(subject),evidence=evidence))

    def result(self, **summary):
        return dict(summary=summary,findings=self.items,records=self.table)


UI={
    "en":["Review first","Investigate","Data gap","Observation","Evidence","Recommended checks",
          "No rule triggered for the supplied evidence. Verify coverage before drawing conclusions.",
          "Results are limited to the supplied data. See report.json for all records.","Next step","Scope"],
    "pl":["Najpierw sprawdź","Do zbadania","Brak danych","Obserwacja","Dowody","Zalecane kontrole",
          "Żadna reguła nie wykryła problemu w dostarczonych danych. Sprawdź zakres analizy.",
          "Wnioski dotyczą dostarczonych danych. Pełne wyniki znajdziesz w report.json.","Następny krok","Zakres"]
}
LEVELS=["priority","review","missing","info"]


def analyze(data, analyze_fn, rules, title):
    result=analyze_fn(data)
    for item in result["findings"]:
        level,_,_=rules[item["code"]]
        item["level"]=level
    result["findings"].sort(key=lambda it: LEVELS.index(it["level"]))
    result["tool"]=title
    return result


def pack(result, rules, lang):
    base=lang.lower().split("-")[0]
    idx=2 if base=="pl" else 1
    return dict(lang=lang,ui=UI["pl" if idx==2 else "en"][:],
                messages={i["code"]:rules[i["code"]][idx] for i in result["findings"]},
                decision="",next_steps=[])


def render(result, rules, lang, custom=None):
    check(re.fullmatch(r"[a-zA-Z]{2,3}(?:-[a-zA-Z0-9]{2,8}){0,3}",lang),"Invalid language tag.")
    base=lang.lower().split("-")[0]
    default=pack(result,rules,lang)
    check(custom is not None or base in UI,"Create a localized --template and use --brief.")
    d=default if custom is None else custom
    check(d["lang"]==lang and isinstance(d["messages"],dict),"Brief must match the language.")
    check(set(default["messages"]).issubset(d["messages"]),"Missing translations in brief.")
    ui=strings(d["ui"])
    check(len(ui)==len(UI["en"]),"Missing interface translations.")
    steps=strings(d.get("next_steps",[]))
    check(len(steps)<=5, "Limit the report to five next steps.")
    intro=d.get("decision","")
    if intro:
        intro=text(intro)
    def esc(s):
        return html.escape(str(s),quote=True)
    def md(s):
        value=" ".join(esc(s).split())
        for c in "[]|`*_":
            value=value.replace(c,f"&#{ord(c)};")
        return value
    def compact(obj):
        return " · ".join(f"{k} = {json.dumps(v,ensure_ascii=False,allow_nan=False)}" for k,v in obj.items())
    title=result["tool"]
    direction="rtl" if base in ("ar","he","ur","fa","ps","dv","yi") else "ltr"
    body=[f'<!doctype html><html lang="{lang}" dir="{direction}"><head><meta charset="utf-8">',
          '<meta name="viewport" content="width=device-width,initial-scale=1">',
          """<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">""",
          f'<title>{esc(title)}</title>',"""<style>
body{max-width:860px;margin:36px auto;padding:0 6%;font:16px/1.53 system-ui,sans-serif;color:#102940;overflow-wrap:anywhere}
header{border-top:5px solid #007968}h1{line-height:1.15;font-size:clamp(24px,5vw,36px)}h2{font-size:21px;margin-top:30px}
article{border-block-start:1px solid #c5d5da;padding:15px 0;break-inside:avoid}
b{color:#00695d}strong{font-size:18px}article.priority b{color:#a53625}article.missing b{color:#805009}
p{margin:8px 0}code{display:block;color:#365162;font:14px/1.5 monospace;padding:10px;background:#eff5f5;white-space:pre-wrap;direction:ltr}
aside{background:#e2f5ee;padding:15px;font-size:17px}footer{margin-top:24px;color:#516376;font-size:14px}
@media print{body{margin:0;padding:0}h2{break-after:avoid}}</style></head><body>""",
          f"<header><h1>{esc(title)}</h1></header>"]
    lines=["# "+md(title),""]
    if intro:
        body.append("<aside>"+esc(intro)+"</aside>")
        lines.extend([md(intro),""])
    if steps:
        body.append("<h2>"+esc(ui[8])+"</h2><ol>"+"".join("<li>"+esc(v)+"</li>" for v in steps)+"</ol>")
        lines.extend(["## "+md(ui[8]),""]+[f"{idx+1}. "+md(v) for idx,v in enumerate(steps)]+[""])
    scope=compact(result["summary"])
    body.append(f"<h2>{esc(ui[9])}</h2><code>{esc(scope)}</code><h2>{esc(ui[5])}</h2>")
    lines.extend(["## "+md(ui[9]),"",md(scope),"","## "+md(ui[5]),""])
    if not result["findings"]:
        lines.extend([md(ui[6]),""])
        body.append("<p>"+esc(ui[6])+"</p>")
    for f in result["findings"][:100]:
        level=f["level"]
        label=ui[LEVELS.index(level)]
        msg=text(d["messages"][f["code"]])
        evidence=compact(f["evidence"])
        subject=f["subject"]
        lines.extend(["### "+md(label)+" · "+md(subject),"",md(msg),""])
        body.append(f'<article class="{level}"><b>{esc(label)}</b> · <strong>{esc(subject)}</strong><p>{esc(msg)}</p>')
        if evidence:
            lines.extend(["**"+md(ui[4])+"**  ",md(evidence),""])
            body.append("<code>"+esc(evidence)+"</code>")
        body.append("</article>")
    note=f'{min(100,len(result["findings"]))} / {len(result["findings"])} · {ui[7]}'
    lines.append(md(note))
    body.append("<footer>"+esc(note)+"</footer></body></html>")
    result["language"]=lang
    result["decision"]=intro
    result["next_steps"]=steps
    for f in result["findings"]:
        f["action"]=text(d["messages"][f["code"]])
    return "\n".join(lines)+"\n","\n".join(body)


def cli(title, analyze_fn, rules):
    p=argparse.ArgumentParser(description=title+" • offline analysis")
    p.add_argument("input",type=Path)
    p.add_argument("--out",type=Path,help="new output directory")
    p.add_argument("--lang",default="en")
    x=p.add_mutually_exclusive_group()
    x.add_argument("--template",type=Path,help="new file for translation or a decision brief")
    x.add_argument("--brief",type=Path,help="localized template with decision and next steps")
    args=p.parse_args()
    try:
        if hasattr(sys.stdout,"reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
        data=load(args.input)
        result=analyze(data,analyze_fn,rules,title)
        if args.template:
            check(not args.out,"Use --template separately from --out.")
            with args.template.open("x", encoding="utf-8") as file:
                json.dump(pack(result,rules,args.lang),file,ensure_ascii=False,indent=2)
            return
        md,web=render(result,rules,args.lang,load(args.brief) if args.brief else None)
        raw=json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)
        if args.out:
            args.out.mkdir(parents=True,exist_ok=False)
            for ext,doc in (("md",md),("html",web),("json",raw)):
                (args.out/("report."+ext)).write_text(doc,encoding="utf-8")
        print(md)
    except FileExistsError:
        p.error("Choose a new file or folder to keep existing results.")
    except (ValueError,TypeError,OSError,KeyError,AttributeError,OverflowError,RecursionError) as err:
        p.error(str(err)[:160] if type(err) in (ValueError,KeyError) else "Check input format, size, fields and paths.")
