"""yaSEO Analytics • offline evidence checks."""
from core import (Report, check, choice, cli, day, flag, norm, number, ratio, rows, strings, text, url, windows)

TITLE="yaSEO Analytics"
RULES={
    "definition": ("missing", "Verify that key event definitions and counting settings match both periods. Event deltas are withheld.", "Potwierdź zgodność definicji i sposobu zliczania zdarzeń w obu okresach. Pominięto ich różnicę."),
    "limitations": ("missing", "Inspect thresholding, sampling and incomplete report flags before comparing key events.", "Sprawdź progowanie, próbkowanie i kompletność danych przed oceną zdarzeń."),
    "denominator": ("review", "Events with zero sessions need a scope check. Do not divide by zero.", "Sprawdź zakres danych dla zdarzeń bez sesji. Pomiń dzielenie przez zero."),
    "unknown": ("review", "Check missing landing pages, channel assignment and aggregate buckets.", "Sprawdź brakujące strony wejścia, przypisanie kanału i grupy zbiorcze."),
    "pair": ("missing", "One window lacks this page and channel combination. Check coverage.", "Brak tej pary strony i kanału w jednym z okresów. Sprawdź zakres danych."),
    "lost": ("priority", "Key events disappeared while visits continued. Verify tracking and the actual customer journey first.", "Zdarzenia zniknęły mimo trwających wizyt. Sprawdź pomiar i działanie ścieżki klienta."),
    "fewer": ("review", "Key events declined. Separate traffic volume, audience mix and tracking changes.", "Spadła liczba zdarzeń. Rozdziel zmiany ruchu, odbiorców i pomiaru."),
    "extra": ("priority", "More events than expected at this stage. Trace duplicate handlers and overlapping triggers.", "Na tym etapie jest za dużo zdarzeń. Sprawdź powielone funkcje i reguły wyzwalania."),
    "missing": ("priority", "Fewer events than expected. Find the first failing stage and confirm consent state.", "Jest mniej zdarzeń, niż oczekiwano. Znajdź pierwszy brakujący etap i sprawdź stan zgód."),
    "match": ("info", "Observed count matches the controlled expectation at this stage only.", "Liczba zdarzeń zgadza się z oczekiwaniem na tym etapie testu."),
}


def audit(d):
    out=Report()
    prop=text(d["property"])
    zone=text(d["timezone"])
    days=windows(d)
    stable=flag(d.get("definition_stable",False))
    issues=strings(d.get("limitations",[]))
    if not stable:
        out.add("definition",prop)
    if issues:
        out.add("limitations",prop,flags=issues)
    groups={}
    data=rows(d,"rows",optional=True,limit=100000)
    checks=rows(d,"checks",optional=True)
    check(data or checks,"Supply acquisition data or a controlled test.")
    for row in data:
        period=choice(row["period"],["before","after"])
        page=text(row["page"])
        check("?" not in page and "#" not in page and "@" not in page,"Use redacted landing paths without query strings.")
        channel=text(row["channel"])
        key=(page,channel)
        check(period not in groups.setdefault(key,{}),"Duplicate period and page/channel.")
        sessions=number(row["sessions"],integer=True)
        engaged=number(row["engaged"],integer=True)
        check(engaged<=sessions,"Engaged sessions exceed sessions. Check the grain.")
        events=number(row["events"])
        groups[key][period]=dict(sessions=sessions,engaged=engaged,key_events=events,
                                  engagement_rate=ratio(engaged,sessions),events_per_session=ratio(events,sessions))
        if not sessions and events:
            out.add("denominator",page,channel=channel,period=period)
        if page in ("(not set)","(other)") or channel in ("Unassigned","(not set)","(other)"):
            out.add("unknown",page,channel=channel,period=period,sessions=sessions)
    for (page,channel),pair in sorted(groups.items()):
        rec=dict(page=page,channel=channel,**pair)
        out.table.append(rec)
        if len(pair)!=2:
            out.add("pair",page,channel=channel)
            continue
        a,b=pair["before"],pair["after"]
        rec["sessions_delta"]=b["sessions"]-a["sessions"]
        if not stable or issues:
            continue
        delta=b["key_events"]-a["key_events"]
        rec["events_delta"]=delta
        if a["key_events"]>0 and b["key_events"]==0 and b["sessions"]>0:
            out.add("lost",page,channel=channel,before=a["key_events"],after=0,sessions=b["sessions"])
        elif delta<0:
            out.add("fewer",page,channel=channel,events_delta=delta,sessions_delta=rec["sessions_delta"])
    seen=set()
    for test in checks:
        action,event=text(test["action"]),text(test["event"])
        stage=choice(test["stage"],["dataLayer","tag","network","debug","backend"])
        ident=(action,event,stage)
        check(ident not in seen,"Duplicate test scope.")
        seen.add(ident)
        expected=number(test["expected"],integer=True)
        actual=number(test["observed"],integer=True)
        tag="match" if actual==expected else ("extra" if actual>expected else "missing")
        out.add(tag,action,event=event,stage=stage,expected=expected,observed=actual)
        out.table.append(dict(action=action,event=event,stage=stage,expected=expected,observed=actual))
    return out.result(property=prop,timezone=zone,days=days,before=d["before"],after=d["after"],
                      groups=len(groups),tests=len(seen),event_comparison=bool(data and stable and not issues))


if __name__=="__main__":
    cli(TITLE, audit, RULES)
