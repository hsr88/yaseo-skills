"""Generate private Markdown, HTML and JSON reports. No pip dependencies."""
import argparse
import html
import json
from pathlib import Path
import sys
from language import Language
from metrics import parse, compare, LIMITS, PHASES

METRIC = {"lcp_ms": "LCP", "cls": "CLS", "inp_ms": "INP", "tbt_ms": "TBT", "ttfb_ms": "TTFB"}


def metric(k, t):
    return METRIC[k] if k in METRIC else t(k)


def phase(k, t):
    return k if k == "TTFB" else t(k)


def fmt(k, v, t, signed=False):
    if v is None:
        return "—"
    text = f"{v:.6f}".rstrip("0").rstrip(".").replace(".", t.decimal)
    return ("+" if signed and v>0 else "") + text + ("" if k=="cls" else " ms")


def verdict(r, t):
    f = r.get("field")
    if not f:
        return t("no_assessment")
    msg = t(f["verdict"])
    if f["inp_exception"]:
        msg += " (" + t("inp_rule") + ")"
    return msg + " · " + t(f["scope"])


def recommend(r, t=None):
    t = t or Language()
    f, lab = r["field"], r["lab"] or {}
    s, phases = lab.get("stats",{}),lab.get("phases_pct",{})
    out = []

    def add(why,check,verify):
        out.append([why,t(check),t(verify)])

    if not f:
        add(t("no_field"),"get_field","verify_field")
    elif f["scope"]!="url":
        add(t("group_result"),"check_group","verify_group")
    if f and f["verdict"]=="incomplete":
        add(t("partial"),"check_partial","verify_partial")
    queue=[]
    for k in LIMITS:
        status = f["bands"][k] if f else "missing"
        if status in ("poor","improve"):
            queue.append((0 if status=="poor" else 1,k,"p75 "+metric(k,t)+" "+fmt(k,f["values"][k],t)))
        elif k in s and s[k]["median"]>LIMITS[k][0]:
            queue.append((2,k,t("lab_signal")+" · "+metric(k,t)+" "+fmt(k,s[k]["median"],t)))
    if "interaction_ms" in s and s["interaction_ms"]["median"]>200:
        queue.append((2,"inp_ms",t("interaction_ms")+" "+fmt("interaction_ms",s["interaction_ms"]["median"],t)))
    if "tbt_ms" in s and s["tbt_ms"]["median"]>200:
        queue.append((3,"inp_ms",t("tbt_signal")+" "+fmt("tbt_ms",s["tbt_ms"]["median"],t)))
    done=set()
    for _,k,why in sorted(queue):
        if k in done:
            continue
        done.add(k)
        if k=="lcp_ms":
            clue=max(phases,key=phases.get) if phases else None
            checks = ("ttfb_check","discovery","transfer","render")
            check = checks[PHASES.index(clue)] if clue else "locate"
            if f and f["bands"][k] in ("poor","improve") and k in s and s[k]["median"]<=LIMITS[k][0]:
                check="conflict"
            elif ["loading","lazy"] in lab.get("clues",[]) and not clue:
                check="lazy"
            add(why,check,"verify_lcp")
        elif k=="inp_ms":
            add(why,"check_inp","verify_inp")
        else:
            add(why,"check_cls","verify_cls")
    for change in r.get("comparison",{}).get("changes",[]):
        if change["delta"] <= 0:
            continue
        key = change["metric"]
        reason = t("increase",scope=t(change["kind"]),metric=metric(key,t),amount=fmt(key,change["delta"],t,True))
        out.insert(0,[reason,t("repeat" if change["kind"]=="lab" else "dates"),t("tradeoff")])
    if not done and not r.get("comparison",{}).get("changes"):
        add(t("no_change"), "baseline","retest")
    if not out:
        add(t("no_regression"),"coverage","save")
    return out


def sections(r, t):
    f,l=r["field"],r["lab"]
    info, groups=list(r["notes"]),[]

    def columns(*keys):
        return [t(k) for k in keys]

    if r["device"]=="unknown":
        info.append(t("unknown_device"))
    if r["query_removed"]:
        info.append(t("query"))
    if f:
        dates=(f["start"] or "?")+" – "+(f["end"] or "?") if f["start"] or f["end"] else t("no_dates")
        cap=("CrUX" if f["source"]=="crux" else f["source"].upper())+" · "+f["key"]+" · "+dates
        if f["segment"]:
            cap+=" · "+f["segment"]
        if f["inp_exception"]:
            info.append(t("inp_notice"))
        if f["scope"]!="url":
            info.append(t("scope_notice"))
        if f["source"] in ("rum","gsc"):
            info.append(t("provider"))
        groups.append((t("field")+" · p75",cap,columns("metric","result","good_limit","status"),
                       [[metric(k,t),fmt(k,f["values"][k],t),fmt(k,LIMITS[k][0],t),t(f["bands"][k])] for k in LIMITS]))
    if l:
        if l["n"]==1:
            info.append(t("single"))
        cap=(l["profile"] or t("unknown_profile"))+" · "+t("profile")
        groups.append((t("lab"),cap,columns("measurement","median","min","max")+["n"],
                       [[metric(k,t),fmt(k,s["median"],t),fmt(k,s["minimum"],t),fmt(k,s["maximum"],t),str(s["n"])]
                        for k,s in l["stats"].items()]))
        if l["phases_pct"]:
            groups.append((t("breakdown"),t("shares",n=l["phase_runs"]),columns("phase","duration","share"),
                           [[phase(k,t),fmt("time",l["phases_ms"][k],t),str(v).replace(".",t.decimal)+"%"]
                            for k,v in l["phases_pct"].items()]))
        if l["clues"]:
            groups.append((t("clues"),t("shift_note"),columns("type","observation"),
                           [["LCP" if k=="element" else t(k),v] for k,v in l["clues"]]))
    if r.get("comparison"):
        change=r["comparison"]
        info.extend(change["notes"])
        if change["changes"]:
            desc=t("direction")
            if change.get("period_before") and all(change["period_before"]):
                desc+=" "+t("period",dates=" – ".join(change["period_before"]))
            groups.append((t("compare"),desc,columns("scope","metric","before","after","change","note"),
                           [[t(d["kind"]),metric(d["metric"],t),fmt(d["metric"],d["before"],t),fmt(d["metric"],d["after"],t),
                             fmt(d["metric"],d["delta"],t,True),d["note"] or "—"] for d in change["changes"]]))
        if change.get("phase_deltas"):
            groups.append((t("phase_changes"),t("phase_note"),columns("phase","before","after","change"),
                           [[phase(d["name"],t),fmt("ms",d["before"],t),fmt("ms",d["after"],t),fmt("ms",d["delta"],t,True)]
                            for d in change["phase_deltas"]]))
    groups.append((t("actions"),t("action_note"),columns("why","test","verify"),r["actions"]))
    return info,groups


def documents(r, t):
    esc=lambda t:html.escape(str(t),quote=True)
    def md(t):
        return esc(t).replace("|","&#124;").replace("[","&#91;").replace("]","&#93;").replace(chr(96),"&#96;")
    title=verdict(r,t)
    cap=t(r["device"])+" · "+r["url"]
    if r.get("field") and r["field"]["scope"]=="origin" and not r["lab"]:
        cap=t(r["device"])+" · "+r["field"]["key"]
    info,groups=sections(r,t)
    lines=["# yaSEO · Core Web Vitals", "", "## "+md(title), "", md(cap), ""]
    buf=['<!doctype html><html lang="'+esc(t.tag)+'" dir="'+("rtl" if t.rtl else "ltr")+'"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
         '<meta http-equiv="Content-Security-Policy" content="default-src \x27none\x27; style-src \x27unsafe-inline\x27"><title>yaSEO · Core Web Vitals</title>',
         """<style>*{box-sizing:border-box}body{max-width:980px;margin:auto;padding:30px 5%;font:16px/1.5 system-ui,sans-serif;color:#142942;overflow-wrap:anywhere}
         header{border-top:5px solid #007466;padding:22px 0 0}strong,h2{color:#006458}h1{font-size:clamp(23px,4vw,36px);line-height:1.13;margin:14px 0}
         h2{margin:28px 0 5px;font-size:21px}p{margin:6px 0 14px;color:#42596a}aside{background:#ffefd6;padding:10px 14px;margin:6px 0}
         table{width:100%;border-collapse:collapse;font-size:14px}td,th{padding:10px;border-bottom:1px solid #d5e0e5;text-align:start;vertical-align:top}
         th{background:#e8f4f0}td:first-child{font-weight:600;min-width:100px}div{overflow:auto}footer{margin-top:22px;color:#42596a;font-size:13px}
         @media(max-width:620px){table{min-width:540px}}@media print{body{padding:0}tr,h2,p{break-inside:avoid}h2,p{break-after:avoid}div{overflow:visible}td,th{font-size:10pt;padding:6px}}</style>""",
         "<header><strong>yaSEO / Core Web Vitals</strong><h1>"+esc(title)+"</h1><p>"+esc(cap)+"</p></header>"]
    change=(r.get("comparison") or {}).get("changes",[])
    lab_changes=[d for d in change if d["kind"]=="lab"]
    if lab_changes:
        ups=[d for d in lab_changes if d["delta"]>0]
        downs=[d for d in lab_changes if d["delta"]<0]
        def summary(ds):
            return ", ".join(metric(d["metric"],t)+" "+fmt(d["metric"],d["delta"],t,True) for d in ds)
        if ups and downs:
            info.insert(0,t("mixed",better=summary(downs),worse=summary(ups)))
    for s in info:
        lines.extend(["> "+md(s),""])
        buf.append("<aside>"+esc(s)+"</aside>")
    for name, note, cols, rows in groups:
        lines.extend(["## "+md(name),"",md(note),"","| "+" | ".join(cols)+" |","|"+"---|"*len(cols)])
        buf.append("<section><h2>"+esc(name)+"</h2><p>"+esc(note)+"</p><div><table><thead><tr>"+"".join("<th>"+esc(c)+"</th>" for c in cols)+"</tr></thead><tbody>")
        for row in rows:
            lines.append("| "+" | ".join(md(v) for v in row)+" |")
            buf.append("<tr>"+"".join("<td>"+esc(v)+"</td>" for v in row)+"</tr>")
        lines.append("")
        buf.append("</tbody></table></div></section>")
    foot=t("footer")
    return "\n".join(lines+[md(foot),""]), "\n".join(buf+["<footer>"+esc(foot)+"</footer></html>"])


def load(path):
    if path.stat().st_size>64*1024*1024:
        raise ValueError("The export exceeds 64 MiB. Keep only the relevant metrics.")
    return parse(json.loads(path.read_text(encoding="utf-8-sig")))


def run(path,before=None,out=None,lang="en",translations=None,template=None):
    if template and (out or translations):
        raise ValueError("Generate a template separately, without --out or --translations.")
    catalog = None
    if translations:
        if translations.stat().st_size>1024*1024:
            raise ValueError("The language file exceeds 1 MiB.")
        catalog = json.loads(translations.read_text(encoding="utf-8-sig"))
    t=Language(lang, catalog, collect=bool(template))
    result=load(path)
    result["language"]=t.tag
    result["notes"]=[t.source_note(note) for note in result["notes"]]
    if before:
        result["comparison"]=compare(load(before),result,t)
    result["actions"]=recommend(result,t)
    md,web=documents(result,t)
    if template:
        t.write_template(template)
        return str(template)
    if out:
        out.mkdir(parents=True,exist_ok=False)
        for ext,body in [("html",web),("md",md),("json",json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False))]:
            (out/("report."+ext)).write_text(body,encoding="utf-8")
    return md


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input",type=Path)
    cli.add_argument("--before",type=Path,help="previous measurement")
    cli.add_argument("--out",type=Path,help="new directory for all three reports")
    cli.add_argument("--lang",default="en",help="report language tag, e.g. en (default), pl or fr-CA")
    cli.add_argument("--template",type=Path,help="write only the English message templates needed for this report")
    cli.add_argument("--translations",type=Path,help="translated JSON template matching --lang")
    args=cli.parse_args()
    try:
        if hasattr(sys.stdout,"reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
        print(run(args.input,args.before,args.out,args.lang,args.translations,args.template))
    except FileExistsError:
        cli.error("Choose a new output name to preserve existing files.")
    except (ValueError,OSError,TypeError,KeyError,AttributeError,OverflowError,RecursionError) as err:
        cli.error(str(err) if type(err) in (ValueError, KeyError) else "Check JSON format, fields, path and permissions.")
