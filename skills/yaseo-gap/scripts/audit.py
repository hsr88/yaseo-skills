"""yaSEO Competitor Gap • offline evidence checks."""
from core import (Report, check, choice, cli, day, flag, norm, number, ratio, rows, strings, text, url, windows)

TITLE="yaSEO Competitor Gap"
RULES={
    "exclude": ("info", "Exclude irrelevant demand and competitor-branded navigation from the opportunity list.", "Wyłącz niedopasowane i nawigacyjne frazy konkurencji z listy szans."),
    "no_rival": ("missing", "No selected competitor is visible in this sample. Verify the competitor set.", "W próbce brakuje wybranych konkurentów. Zweryfikuj zestaw domen."),
    "unknown": ("missing", "Your ranking was not verified. Do not label this a missing topic.", "Brak potwierdzonej pozycji Twojej witryny. Nie klasyfikuj jako luki."),
    "refresh": ("review", "An existing candidate did not appear at the checked depth. Review indexing and intent before creating anything.", "Istniejąca strona nie pojawiła się w badanym zakresie. Sprawdź indeksację i intencję przed dodaniem treści."),
    "absent": ("review", "The site was absent to the observed depth. Check the inventory before proposing a new page.", "Witryny nie ma w sprawdzonym zakresie. Przejrzyj istniejące treści przed propozycją nowej strony."),
    "weak": ("review", "Compare the higher-ranking pages with the existing result and identify a specific unmet need.", "Porównaj wyższe wyniki z obecną stroną i ustal brakujący element."),
    "defend": ("info", "The site is ahead of or tied with the observed rivals. Protect the current result.", "Witryna wyprzedza wskazanych konkurentów lub z nimi remisuje. Chroń obecny wynik."),
}


from urllib.parse import urlsplit


def domain(value):
    name=text(value,"domain").lower().rstrip(".")
    check("." in name and not any(c in name for c in "/ ?#:@"),"Use a bare host name.")
    return name.encode("idna").decode("ascii")


def belongs(page,site):
    host=domain(urlsplit(url(page)).hostname)
    return host==site or host.endswith("."+site)


def audit(d):
    out=Report()
    own=domain(d["domain"])
    competitors={domain(x) for x in strings(d["competitors"])}
    check(competitors and own not in competitors,"Check competing domains.")
    sites=sorted(competitors|{own})
    check(not any(a!=b and a.endswith("."+b) for a in sites for b in sites),"Use disjoint domain scopes.")
    depth=number(d["depth"],integer=True,minimum=1)
    scope={k:text(d[k]) for k in ("market","language","device","source","date")}
    day(scope["date"])
    seen=set()
    counts={c:0 for c in competitors}
    for r in rows(d,"queries"):
        q=norm(r["query"])
        check(q not in seen,"Duplicate query in this market.")
        seen.add(q)
        check(all(r.get(k,scope[k])==scope[k] for k in scope) and r.get("depth",depth)==depth,"Split different SERP snapshots.")
        relevance=choice(r["fit"],["high","medium","low","exclude"])
        intent=text(r["intent"])
        own_checked=flag(r.get("checked",False))
        matches={}
        for hit in rows(r,"results",optional=True):
            page=url(hit["url"])
            rank=number(hit["rank"],integer=True,minimum=1)
            check(rank<=depth,"Rank exceeds observed depth.")
            for c in sites:
                if belongs(page,c):
                    if c not in matches or rank<matches[c]["rank"]:
                        matches[c]=dict(rank=rank,url=page)
        rivals={c:m for c,m in matches.items() if c!=own}
        rank=matches[own]["rank"] if own in matches else None
        better=sorted(c for c,m in rivals.items() if rank is None or m["rank"]<rank)
        existing=url(r["candidate"]) if r.get("candidate") else None
        check(not existing or belongs(existing,own),"Candidate must be an owned URL.")
        if relevance=="exclude" or flag(r.get("competitor_brand",False)):
            state="exclude"
        elif not rivals:
            state="no_rival"
        elif rank is None and not own_checked:
            state="unknown"
        elif rank is None:
            state="refresh" if existing else "absent"
        elif better:
            state="weak"
        else:
            state="defend"
        if state!="exclude":
            for c in rivals:
                counts[c]+=1
        rec=dict(query=q,intent=intent,fit=relevance,status=state,own_rank=rank,competitors=rivals,
                 better=better,existing=existing or matches.get(own,{}).get("url"),
                 volume=number(r["volume"]) if r.get("volume") is not None else None)
        out.table.append(rec)
    order={"high":0,"medium":1,"low":2,"exclude":3}
    out.table.sort(key=lambda x:(order[x["fit"]],-len(x["better"]),-(x["volume"] or 0),x["query"]))
    for r in out.table:
        out.add(r["status"],r["query"],fit=r["fit"],intent=r["intent"],own=r["own_rank"],
                higher_ranked_competitors=r["better"],existing=r["existing"],volume=r["volume"])
    return out.result(domain=own,depth=depth,queries=len(seen),competitor_presence=dict(sorted(counts.items())),**scope)


if __name__=="__main__":
    cli(TITLE, audit, RULES)
