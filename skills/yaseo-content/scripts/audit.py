"""yaSEO Content Audit • offline evidence checks."""
from core import (Report, check, choice, cli, day, flag, norm, number, ratio, rows, strings, text, url, windows)

TITLE="yaSEO Content Audit"
RULES={
    "value": ("info", "Protect existing business or link value in any change. Verify the replacement journey.", "Przy zmianach zachowaj wartość biznesową i linki. Sprawdź ścieżkę użytkownika."),
    "unknown": ("missing", "One or both click counts are absent. Verify complete page-level data.", "Brak liczby kliknięć w co najmniej jednym okresie. Sprawdź dane stron."),
    "new": ("review", "The page lacks a full baseline. Recheck after a complete comparison window.", "Stronie brakuje pełnego okresu bazowego. Sprawdź po zebraniu danych."),
    "season": ("review", "Check the equivalent season last year before treating the movement as decay.", "Porównaj analogiczny sezon ubiegłego roku przed oceną spadku."),
    "update": ("priority", "Investigate the loss by query, indexing status and changes in search intent. Test a targeted update.", "Sprawdź utracone zapytania, indeksację i zmiany intencji. Przetestuj punktową aktualizację."),
    "quiet": ("review", "Check indexing, purpose and assisted value. Zero clicks alone do not justify deletion.", "Sprawdź indeksację, cel i rolę strony. Zerowy ruch nie uzasadnia usunięcia."),
    "small": ("review", "The earlier sample is small. Compare a longer period.", "Mała próba początkowa. Porównaj dłuższy okres."),
    "facts": ("priority", "Verify outdated claims against primary sources and update the affected section.", "Zweryfikuj nieaktualne informacje u źródła i popraw konkretną sekcję."),
    "broad": ("missing", "This query has too many pages for a reliable pair review. Segment by template or intent.", "Zbyt wiele stron na tę frazę. Podziel je według szablonu lub intencji."),
    "pair": ("review", "Inspect shared intent and changes in the ranking URL. Compare unique sections before considering consolidation.", "Sprawdź wspólną intencję i zmiany widocznego adresu. Porównaj unikalne sekcje przed decyzją o połączeniu."),
    "split": ("review", "Verify distinct tasks and differentiate page sections. Query overlap alone cannot establish competition.", "Zweryfikuj różne potrzeby i rozdziel zakres treści. Same wspólne frazy nie potwierdzają konkurencji."),
}


from collections import defaultdict
from itertools import combinations


def audit(d):
    days=windows(d)
    today=day(d["after"][1])
    out=Report()
    floor=number(d.get("min_clicks",20),integer=True,minimum=1)
    threshold=number(d.get("overlap",0.5),minimum=0.01)
    check(threshold<=1,"Overlap must be a fraction.")
    pages={}
    by_query=defaultdict(list)
    for p in rows(d,"pages",limit=5000):
        u=url(p["url"])
        check(u not in pages,"Duplicate URL.")
        intent=norm(p["intent"]) if p.get("intent") else None
        published=day(p["published"]) if p.get("published") else None
        check(not published or published<=today,"Future publication date.")
        seasonal=flag(p.get("seasonal",False))
        essential=flag(p.get("essential",False))
        events=number(p["key_events"]) if p.get("key_events") is not None else None
        links=number(p["referring_domains"],integer=True) if p.get("referring_domains") is not None else None
        protected=essential or bool(events) or bool(links)
        q={}
        for row in rows(p,"queries",optional=True,limit=500):
            key=norm(row["query"])
            check(key not in q,"Duplicate normalized query for page.")
            q[key]=number(row["impressions"],integer=True,minimum=1)
            by_query[key].append(u)
        a=number(p["before_clicks"],integer=True) if p.get("before_clicks") is not None else None
        b=number(p["after_clicks"],integer=True) if p.get("after_clicks") is not None else None
        rec=dict(url=u,intent=intent,before=a,after=b,protected=protected,queries=len(q))
        if protected:
            out.add("value",u,key_events=events,referring_domains=links,essential=essential)
        if a is None or b is None:
            out.add("unknown",u)
        else:
            rec.update(delta_clicks=b-a,relative_change=ratio(b-a,a))
            if published and published>day(d["before"][0]):
                out.add("new",u,published=published.isoformat())
            elif seasonal:
                out.add("season",u,delta_clicks=b-a)
            elif a>=floor and (a-b)/a>=0.2:
                out.add("update",u,delta_clicks=b-a,change=rec["relative_change"])
            elif a==0 and b==0:
                out.add("quiet",u,protected=protected)
            elif a<floor:
                out.add("small",u,baseline=a)
        if flag(p.get("outdated",False)):
            out.add("facts",u)
        pages[u]=(intent,q,protected)
        out.table.append(rec)
    candidates=set()
    for query,urls in by_query.items():
        if len(urls)>100:
            out.add("broad",query,pages=len(urls))
            continue
        candidates.update(combinations(sorted(urls),2))
        check(len(candidates)<=200000,"Split the pages into topic groups.")
    pairs=0
    for u,v in sorted(candidates):
        i,q,guard=pages[u]
        j,r,guard2=pages[v]
        shared=q.keys() & r.keys()
        uni=q.keys() | r.keys()
        weight=sum(min(q[k],r[k]) for k in shared)/sum(max(q.get(k,0),r.get(k,0)) for k in uni)
        if weight<threshold:
            continue
        pairs+=1
        tag="pair" if i and i==j else "split"
        out.add(tag,u,other=v,weighted_overlap=round(weight,4),
                shared_queries=sorted(shared,key=lambda k:(-min(q[k],r[k]),k))[:4],
                protected=guard or guard2)
    out.items.sort(key=lambda i:i["evidence"].get("delta_clicks",0))
    return out.result(before=d["before"],after=d["after"],days=days,pages=len(pages),
                      overlapping_pairs=pairs,review_floor=floor,overlap_threshold=threshold)


if __name__=="__main__":
    cli(TITLE, audit, RULES)
