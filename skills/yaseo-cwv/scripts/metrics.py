"""yaSEO CWV. Parse local measurements without network access (Python 3.10+)."""
from datetime import date
import math
from language import Language, MESSAGES
import json
from hashlib import sha256
from statistics import median
from urllib.parse import urlsplit, urlunsplit

LIMITS = {"lcp_ms": (2500, 4000), "inp_ms": (200, 500), "cls": (.10, .25)}
LAB = ("lcp_ms", "cls", "tbt_ms", "interaction_ms", "ttfb_ms", "longest_task_ms")
DEVICES = ("mobile", "desktop", "tablet", "all", "unknown")
PHASES = ("TTFB", "resourceLoadDelay", "resourceLoadDuration", "elementRenderDelay")
DEV = {"PHONE": "mobile", "DESKTOP": "desktop", "TABLET": "tablet", "ALL": "all",
       "NONE": "all", "UNKNOWN": "unknown", "MOBILE": "mobile"}


def num(v):
    if v is None:
        return None
    if isinstance(v, bool) or not isinstance(v, (int, float, str)):
        raise ValueError("Expected a number or null.")
    try:
        v = float(v)
    except (ValueError, OverflowError):
        raise ValueError("Invalid number. Use a decimal point.") from None
    if v < 0 or not math.isfinite(v):
        raise ValueError("Metrics must be finite and nonnegative.")
    return v


def band(key, value):
    if value is None:
        return "missing"
    lo, hi = LIMITS[key]
    return "good" if value <= lo else "poor" if value > hi else "improve"


def clean_text(v, limit=120):
    return " ".join(str(v or "").split())[:limit]


def address(url, origin=False):
    if not isinstance(url, str) or any(ord(c) < 32 or ord(c) == 127 or c.isspace() or c in '\\<>"' for c in url):
        raise ValueError("Invalid URL.")
    p = urlsplit(url)
    if p.scheme not in ("http", "https") or not p.hostname or p.username is not None:
        raise ValueError("Use an HTTP(S) URL without credentials.")
    if p.port == 0:
        raise ValueError("Invalid port.")
    return urlunsplit((p.scheme, p.netloc.lower(), "" if origin else (p.path or "/"), "", ""))


def period(v):
    if not v:
        return None
    if isinstance(v, dict):
        return date(v["year"], v["month"], v["day"]).isoformat()
    return date.fromisoformat(v).isoformat()


def field(raw, url, device):
    if not raw:
        return None
    source = raw["source"]
    scope = raw["scope"]
    if source not in ("psi", "crux", "rum", "gsc") or scope not in ("url", "origin", "group"):
        raise ValueError("Unknown source or field scope.")
    if source == "gsc" and scope != "group":
        raise ValueError("Set scope=group and supply group_id for GSC groups.")
    if scope == "group" and not clean_text(raw.get("group_id")):
        raise ValueError("Missing group ID.")
    if raw.get("statistic", "p75") != "p75":
        raise ValueError("Field data must describe p75.")
    start, end = period(raw.get("start")), period(raw.get("end"))
    if start and end and start > end:
        raise ValueError("Dates are reversed.")
    vals = {k: num(raw.get(k)) for k in LIMITS}
    if not any(v is not None for v in vals.values()):
        return None
    states = {k: band(k, v) for k, v in vals.items()}
    missing = {k for k, v in vals.items() if v is None}
    # A missing metric in an arbitrary export isn't proof of an insufficient CrUX sample.
    fallback = missing == {"inp_ms"} and raw.get("inp_insufficient") is True and source in ("psi", "crux")
    verdict = "incomplete"
    if not missing or fallback:
        verdict = "pass" if set(states.values()) <= {"good", "missing"} else "fail"
    key = clean_text(raw.get("group_id")) if scope == "group" else address(url, scope == "origin")
    return dict(source=source, scope=scope, key=key, device=device, start=start, end=end,
                values=vals, bands=states, verdict=verdict, inp_exception=fallback,
                segment=clean_text(raw.get("segment")))


def lab(raw, url, device):
    if not raw:
        return None
    runs = raw.get("runs")
    if not isinstance(runs, list) or not 1 <= len(runs) <= 100:
        raise ValueError("Supply 1–100 lab runs.")
    profile = clean_text(raw.get("profile"))
    samples, phases, clues, durations = [], [], [], []
    for row in runs:
        if not isinstance(row, dict):
            raise ValueError("Each run must be an object.")
        if "inp_ms" in row:
            raise ValueError("Use interaction_ms for an interaction test. Keep field INP separate.")
        vals = {k: num(row.get(k)) for k in LAB}
        if not any(v is not None for v in vals.values()):
            raise ValueError("The run contains no numeric measurements.")
        samples.append(vals)
        parts = row.get("breakdown_ms")
        if parts is not None:
            if not isinstance(parts, list) or len(parts) != 4 or any(v is None for v in parts):
                raise ValueError("Supply four LCP phases in milliseconds.")
            parts = list(map(num, parts))
            if vals["lcp_ms"] is None or sum(parts) == 0 or abs(sum(parts)-vals["lcp_ms"]) > 5:
                raise ValueError("Phase durations must add up to LCP for the same run (±5 ms).")
            phases.append([p / sum(parts) for p in parts])
            durations.append(parts)
        for k in ("element", "shifted", "event", "loading", "priority", "interaction_target"):
            if row.get(k):
                clues.append([k, clean_text(row[k], 90)])
    stats = {}
    for k in LAB:
        seq = [v[k] for v in samples if v[k] is not None]
        if seq:
            stats[k] = dict(median=median(seq), minimum=min(seq), maximum=max(seq), n=len(seq))
    shares = {p: round(100*median(row[i] for row in phases), 2)
              for i, p in enumerate(PHASES)} if phases else {}
    times = {p: median(row[i] for row in durations) for i, p in enumerate(PHASES)} if durations else {}
    return dict(key=address(url), device=device, profile=profile, n=len(runs), stats=stats, phases_ms=times,
                phases_pct=shares, phase_runs=len(phases), clues=[list(v) for v in dict.fromkeys(map(tuple, clues))][:24])


def crux(data):
    rec = data["record"]
    key = rec["key"]
    page = key.get("url") or key.get("origin")
    dev = DEV.get(str(key.get("formFactor", "ALL")).upper(), "unknown")
    span = rec.get("collectionPeriod") or {}
    f = dict(source="crux", scope="url" if key.get("url") else "origin",
             start=span.get("firstDate"), end=span.get("lastDate") or span.get("endDate"))
    metrics = rec["metrics"]
    for k, name in zip(LIMITS, ("largest_contentful_paint", "interaction_to_next_paint", "cumulative_layout_shift")):
        f[k] = metrics.get(name, {}).get("percentiles", {}).get("p75")
    return dict(yaseo=1, url=page, device=dev, field=f)


def psi_experience(data, page):
    exp = data.get("loadingExperience") or {}
    origin = data.get("originLoadingExperience") or {}
    use_origin = not exp.get("metrics")
    if use_origin:
        exp = origin
    met = exp.get("metrics") or {}
    if not met:
        return None
    identity = exp.get("id")
    if identity and address(identity, True) != address(page, True):
        raise ValueError("The field URL does not match the report origin.")
    is_origin = use_origin or exp.get("origin_fallback") or exp.get("originFallback")
    if identity and address(identity) != address(page):
        if urlsplit(identity).path in ("", "/"):
            is_origin = True
        else:
            raise ValueError("The report contains different URL paths. Separate the measurements.")
    def get(*names):
        for m in names:
            if m in met:
                return num(met[m].get("percentile"))
    cls = get("CUMULATIVE_LAYOUT_SHIFT_SCORE")
    if cls is not None and not cls.is_integer():
        raise ValueError("PSI v5 expects CLS in hundredths. Use the yaSEO format for fractional values.")
    inp = get("INTERACTION_TO_NEXT_PAINT", "INTERACTION_TO_NEXT_PAINT_MS")
    return dict(source="psi", scope="origin" if is_origin else "url",
                lcp_ms=get("LARGEST_CONTENTFUL_PAINT_MS"), cls=cls/100 if cls is not None else None,
                inp_ms=inp, inp_insufficient=False)


def lighthouse(data):
    lh = data.get("lighthouseResult") or (data if "audits" in data else {})
    if lh.get("runtimeError"):
        raise ValueError("Lighthouse reported a measurement error.")
    page = lh.get("finalDisplayedUrl") or lh.get("finalUrl") or lh.get("requestedUrl") or data.get("id")
    if not page:
        page = (data.get("loadingExperience") or {}).get("id") or (data.get("originLoadingExperience") or {}).get("id")
    settings = lh.get("configSettings") or {}
    dev = DEV.get(str(settings.get("formFactor", settings.get("emulatedFormFactor")) or "unknown").upper(), "unknown")
    a = lh.get("audits") or {}
    run = {k: (a.get(v) or {}).get("numericValue") for k, v in (
        ("lcp_ms", "largest-contentful-paint"), ("cls", "cumulative-layout-shift"),
        ("tbt_ms", "total-blocking-time"))}
    for slug in ("largest-contentful-paint-element", "lcp-discovery-insight", "lcp-breakdown-insight"):
        items = (a.get(slug, {}).get("details") or {}).get("items") or []
        for item in items:
            if isinstance(item, dict):
                node = item.get("node") or item
                if isinstance(node, dict) and node.get("selector"):
                    run["element"] = node["selector"]
                    break
    def subrows(slug):
        for item in ((a.get(slug,{}).get("details") or {}).get("items") or []):
            if isinstance(item,dict) and item.get("type") == "table":
                yield from item.get("items",[])
    order=("timeToFirstByte","resourceLoadDelay","resourceLoadDuration","elementRenderDelay")
    parts={i.get("subpart"):num(i.get("duration")) for i in subrows("lcp-breakdown-insight")}
    notes=[]
    if run["lcp_ms"] is not None and all(parts.get(k) is not None for k in order):
        candidate=[parts[k] for k in order]
        if sum(candidate)>0 and abs(sum(candidate)-num(run["lcp_ms"]))<=5:
            run["breakdown_ms"]=candidate
        else:
            notes.append(MESSAGES["lh_sum"][0])
    tasks=(a.get("long-tasks",{}).get("details") or {}).get("items") or []
    durations=[num(v["duration"]) for v in tasks if v.get("duration") is not None]
    if durations:
        run["longest_task_ms"]=max(durations)
    nodes=[i for i in subrows("cls-culprits-insight") if (i.get("node") or {}).get("selector")]
    if nodes:
        run["shifted"]=max(nodes,key=lambda i:num(i.get("score")) or 0)["node"]["selector"]
    profile = "LH " + str(lh.get("lighthouseVersion") or "?") + " / " + str(settings.get("throttlingMethod") or "?")
    signature={x:settings.get(x) for x in ("throttling","screenEmulation","emulatedUserAgent","disableStorageReset")}
    profile+=" / "+sha256(json.dumps(signature, sort_keys=True).encode()).hexdigest()[:10]
    lab_data = {"profile": profile, "runs": [run]} if any(run.get(k) is not None for k in LAB) else None
    field_data = psi_experience(data, page)
    if field_data and field_data.get("inp_ms") is None:
        notes.append(MESSAGES["psi_partial"][0])
    return dict(yaseo=1, url=page, device=dev, field=field_data, lab=lab_data, notes=notes)


def parse(data):
    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object.")
    if "error" in data:
        raise ValueError("The API returned an error. No assessment is available.")
    if "record" in data:
        data = crux(data)
    elif any(k in data for k in ("audits", "lighthouseResult", "loadingExperience", "originLoadingExperience")):
        data = lighthouse(data)
    if type(data.get("yaseo")) is not int or data.get("yaseo") != 1:
        raise ValueError("Use yaSEO 1, PSI v5, Lighthouse or CrUX Record JSON.")
    dev, page = data["device"], data["url"]
    if dev not in DEVICES:
        raise ValueError("Unknown device profile.")
    addr = address(page)
    f = field(data.get("field"), page, dev)
    lab_data = lab(data.get("lab"), page, dev)
    if not f and not lab_data:
        raise ValueError("No supported measurements. Missing data must stay unknown.")
    if not isinstance(data.get("notes", []), list):
        raise ValueError("The notes field must be a list.")
    return dict(url=addr, device=dev, field=f, lab=lab_data,
                query_removed=bool(urlsplit(page).query or data.get("query_removed")),
                notes=[clean_text(x, 220) for x in data.get("notes", [])[:8]])


def compare(old, new, t=None):
    """Return observation deltas only within matched measurement cohorts."""
    t = t or Language()
    out = {"changes": [], "notes": []}
    for kind in ("field", "lab"):
        a, b = old.get(kind), new.get(kind)
        why = []
        if not (a and b):
            if a or b:
                out["notes"].append(t("unpaired", scope=t(kind)))
            continue
        if a["device"] != b["device"] or "unknown" in (a["device"], b["device"]):
            why.append(t("mismatch_device"))
        if a["key"] != b["key"] or (kind == "field" and b["scope"] == "group" and address(old["url"],True)!=address(new["url"],True)):
            why.append(t("mismatch_key"))
        if (old["query_removed"] or new["query_removed"]) and b.get("scope") != "origin":
            why.append(t("mismatch_query"))
        if kind == "field":
            if any(a[k]!=b[k] for k in ("source", "scope", "segment")):
                why.append(t("mismatch_source"))
            if a["end"] and b["end"] and a["end"] >= b["end"]:
                why.append(t("mismatch_dates"))
        elif a["profile"]!=b["profile"] or not b["profile"] or "?" in b["profile"]:
            why.append(t("mismatch_profile"))
        if why:
            out["notes"].append(t("skip", scope=t(kind), why=", ".join(why)))
            continue
        if kind == "field":
            if not all(x[t] for x in (a,b) for t in ("start","end")):
                out["notes"].append(t("partial_dates"))
            elif b["start"] <= a["end"]:
                days=(date.fromisoformat(a["end"])-date.fromisoformat(max(a["start"],b["start"]))).days+1
                out["notes"].append(t("overlap", days=days))
            elif (date.fromisoformat(a["end"])-date.fromisoformat(a["start"]))!=(date.fromisoformat(b["end"])-date.fromisoformat(b["start"])):
                out["notes"].append(t("uneven"))
        if kind=="lab" and a["phases_ms"] and b["phases_ms"]:
            out["phase_deltas"] = [
                dict(name=k,before=a["phases_ms"][k],after=b["phases_ms"][k],
                     delta=round(b["phases_ms"][k]-a["phases_ms"][k],6))
                for k in PHASES
            ]
            if min(a["phase_runs"],b["phase_runs"]) < 3 or a["phase_runs"]!=a["n"] or b["phase_runs"]!=b["n"]:
                out["notes"].append(t("few_phases"))
            elements = lambda x: {value for key,value in x["clues"] if key == "element"}
            if not elements(a) or elements(a)!=elements(b) or len(elements(a))!=1:
                out["notes"].append(t("same_element"))
        if kind=="field":
            out["period_before"]=[a["start"],a["end"]]
        for k in LIMITS if kind=="field" else LAB:
            note = ""
            if kind == "field":
                u, v = a["values"][k], b["values"][k]
                if u is None or v is None:
                    continue
            else:
                r, s = a["stats"].get(k), b["stats"].get(k)
                if not r or not s:
                    continue
                u,v = r["median"], s["median"]
                if min(r["n"],s["n"]) < 3 or r["n"] != s["n"]:
                    note = t("small")
                elif max(r["minimum"],s["minimum"]) <= min(r["maximum"],s["maximum"]):
                    note = t("intersect")
                else:
                    note = t("separate")
            out["changes"].append(dict(kind=kind, metric=k, before=u, after=v, delta=round(v-u,6), note=note))
    if not out["changes"] and not out["notes"]:
        out["notes"].append(t("none"))
    return out
