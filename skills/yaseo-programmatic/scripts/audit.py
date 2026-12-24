"""yaSEO Programmatic SEO • offline evidence checks."""
from core import (Report, check, choice, cli, day, flag, norm, number, ratio, rows, strings, text, url, windows)

TITLE="yaSEO Programmatic SEO"
RULES={
    "fields": ("priority", "Hold this page until required source fields are complete.", "Wstrzymaj stronę do uzupełnienia wymaganych danych."),
    "source": ("missing", "Verify provenance and record the actual check date.", "Zweryfikuj źródło i zapisz rzeczywistą datę kontroli."),
    "stale": ("review", "Refresh expired source data before considering a pilot.", "Odśwież przeterminowane dane przed próbą."),
    "utility": ("review", "Demonstrate the specific benefit of this page for a real user task.", "Wykaż konkretną korzyść tej strony dla użytkownika."),
    "doorway": ("priority", "Hold this suspected doorway and inspect whether it solves a distinct task.", "Wstrzymaj potencjalną stronę przejściową i sprawdź jej własną funkcję."),
    "links": ("review", "Verify a useful navigation path before including this page.", "Potwierdź użyteczną ścieżkę nawigacji do tej strony."),
    "placeholder": ("priority", "Unresolved template syntax is visible. Check the build output.", "W treści pozostał znacznik szablonu. Sprawdź wynik kompilacji."),
    "collision": ("priority", "Multiple records produce one URL. Resolve the mapping before deployment.", "Wiele rekordów tworzy ten sam URL. Popraw mapowanie przed wdrożeniem."),
    "intent": ("review", "Several pages serve the same declared task. Review the intended destinations.", "Kilka stron obsługuje ten sam zadeklarowany cel. Zweryfikuj adresy docelowe."),
    "similar": ("review", "Primary copy overlaps after slot normalization. Compare the unique data or function manually.", "Treści są podobne po ujednoliceniu zmiennych. Sprawdź unikalne dane lub funkcję."),
    "many": ("review", "Only the first 100 similar pairs are shown. Check all held IDs in the records.", "Pokazano pierwsze 100 podobnych par. Sprawdź wszystkie wstrzymane rekordy."),
    "pilot": ("info", "Candidates still need editorial and functional review. Test a limited cohort.", "Kandydaci wymagają sprawdzenia treści i funkcji. Przetestuj ograniczoną grupę."),
}


from collections import defaultdict
from itertools import combinations
import re


def shingles(value, substitutions):
    value=norm(value)
    for token in sorted(substitutions,key=len,reverse=True):
        value=re.sub(r"(?<!\w)"+re.escape(norm(token))+r"(?!\w)"," SLOT ",value)
    words=re.findall(r"\w+",value)
    check(words and len(words)<=2500,"Provide 1 to 2500 words of primary content.")
    return {tuple(words[i:i+3]) for i in range(len(words)-2)} or {tuple(words)}


def audit(d):
    out=Report()
    today=day(d["as_of"])
    age=number(d["max_age_days"],integer=True)
    threshold=number(d.get("similarity",0.85),minimum=.01)
    check(threshold<=1,"Use a similarity fraction.")
    required=set(strings(d["required"]))
    check(required,"Define the fields required to solve the user's task.")
    inventory=rows(d,"pages",limit=500)
    seen=set()
    by_path=defaultdict(list)
    by_task=defaultdict(list)
    blocked=defaultdict(set)
    sets={}
    def hold(key,reason,**evidence):
        blocked[key].add(reason)
        out.add(reason,key,**evidence)
    for p in inventory:
        key=text(p["id"])
        check(key not in seen,"Duplicate ID.")
        seen.add(key)
        address=url(p["url"])
        by_path[address].append(key)
        task=norm(p["task"])
        by_task[task].append(key)
        facts=p["fields"]
        check(isinstance(facts,dict),"Provide a fields object.")
        def absent(value):
            if isinstance(value,str):
                return not value.strip() or norm(value) in {"n/a","null","unknown","missing","tbd"}
            return value is None or (isinstance(value,(list,dict)) and not value)
        missing=sorted(k for k in required if absent(facts.get(k)))
        if missing:
            hold(key,"fields",missing=missing)
        if not p.get("source") or not p.get("verified"):
            hold(key,"source")
        else:
            text(p["source"])
            elapsed=(today-day(p["verified"])).days
            check(elapsed>=0,"Verification date cannot be in the future.")
            if elapsed>age:
                hold(key,"stale",age_days=elapsed,max_days=age)
        if not flag(p.get("useful",False)) or not p.get("unique_value"):
            hold(key,"utility")
        else:
            text(p["unique_value"])
        if flag(p.get("doorway",False)):
            hold(key,"doorway")
        if flag(p.get("linked",False)) is False:
            hold(key,"links")
        body=text(p["body"])
        if re.search(r"\{\{.+?\}\}|\$\{.+?\}|\[\[.+?\]\]",body):
            hold(key,"placeholder")
        sets[key]=shingles(body,strings(p.get("slots",[])))
        out.table.append(dict(id=key,url=address,task=task,source=p.get("source"),verified=p.get("verified")))
    for mapping,reason in ((by_path,"collision"),(by_task,"intent")):
        for keys in mapping.values():
            if len(keys)>1:
                for key in keys:
                    hold(key,reason,group_size=len(keys),ids=keys[:6])
    matches=0
    for a,b in combinations(sorted(sets),2):
        x,y=sets[a],sets[b]
        if min(len(x),len(y))/max(len(x),len(y))<threshold:
            continue
        overlap=len(x&y)
        sim=overlap/(len(x)+len(y)-overlap)
        if sim>=threshold:
            matches+=1
            blocked[a].add("similar")
            blocked[b].add("similar")
            if matches<=100:
                out.add("similar",a,other=b,similarity=round(sim,4))
    if matches>100:
        out.add("many","batch",pairs=matches)
    for item in out.table:
        item["reasons"]=sorted(blocked.get(item["id"],[]))
        item["decision"]="hold" if item["reasons"] else "pilot_candidate"
    candidates=[r["id"] for r in out.table if not r["reasons"]]
    if candidates:
        out.add("pilot","batch",count=len(candidates),examples=candidates[:5])
    return out.result(as_of=d["as_of"],pages=len(inventory),hold=len(blocked),pilot_candidates=len(candidates),
                      similar_pairs=matches,threshold=threshold)


if __name__=="__main__":
    cli(TITLE, audit, RULES)
