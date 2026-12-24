"""yaSEO Technical SEO • offline evidence checks."""
from core import (Report, check, choice, cli, day, flag, norm, number, ratio, rows, strings, text, url, windows)

TITLE="yaSEO Technical SEO"
RULES={
    "cycle": ("priority", "Break the redirect loop and verify the final response.", "Usuń pętlę przekierowań i potwierdź kod końcowy."),
    "bad": ("priority", "Restore an intended page or resolve the server error. Verify the actual status and body.", "Przywróć potrzebną stronę lub usuń błąd serwera. Sprawdź kod i treść."),
    "error": ("info", "Check whether this missing page was intentionally retired.", "Sprawdź, czy stronę celowo wycofano."),
    "chain": ("review", "Trace the hops and point internal links directly at the intended final URL.", "Prześledź przekierowania i skieruj linki na końcowy URL."),
    "unknown_dest": ("missing", "Inspect the unobserved destination before changing signals.", "Sprawdź adres docelowy przed zmianą sygnałów."),
    "dead_dest": ("priority", "The redirect ends at an error. Verify the intended replacement.", "Przekierowanie kończy się błędem. Ustal docelową stronę."),
    "location": ("missing", "Capture the Location header and follow the redirect.", "Odczytaj nagłówek Location i sprawdź przekierowanie."),
    "hidden": ("priority", "The crawler may be unable to read noindex. Confirm crawl access and the intended visibility.", "Robot może nie odczytać noindex. Zweryfikuj dostęp i cel widoczności."),
    "blocked": ("priority", "Check the exact crawl rule for the intended page and user agent.", "Sprawdź regułę dostępu dla właściwego robota i strony."),
    "noindex": ("priority", "Verify whether the intended landing page should carry noindex.", "Sprawdź, czy potrzebna strona powinna mieć noindex."),
    "sitemap": ("review", "Align sitemap entries with intended canonical, crawlable and successful pages.", "Uzgodnij mapę z docelowymi adresami kanonicznymi dostępnymi dla robota."),
    "multiple": ("priority", "Resolve conflicting canonical targets across sources.", "Usuń sprzeczne adresy kanoniczne."),
    "canonical_target": ("priority", "Check the canonical destination for blocked access, errors or exclusion directives.", "Zweryfikuj dostęp, status i dyrektywy celu kanonicznego."),
    "canonical_chain": ("review", "Check for a chain of conflicting canonical hints.", "Sprawdź łańcuch wskazań kanonicznych."),
    "title": ("review", "Write a specific page title and check rendered HTML.", "Dodaj opisowy tytuł i sprawdź HTML po renderowaniu."),
    "unlinked": ("review", "Unreachable from the supplied entry in this link graph. Confirm navigation coverage.", "Brak dojścia od punktu startu w badanej sieci linków. Sprawdź kompletność nawigacji."),
    "broken": ("review", "Check the failing link targets and replace links where relevant.", "Sprawdź błędne cele i popraw odnośniki."),
    "js_canonical": ("priority", "Compare initial and rendered canonical tags. Resolve the conflicting source.", "Porównaj adres kanoniczny przed i po renderowaniu. Usuń źródło rozbieżności."),
    "js_only": ("review", "Text appears only after rendering. Verify loading dependencies and crawler rendering.", "Tekst pojawia się po renderowaniu. Sprawdź zależności i widok robota."),
    "duplicates": ("review", "Review pages that share a title for distinct intent and appropriate copy.", "Sprawdź intencję i tytuły stron o tej samej nazwie."),
}


from collections import defaultdict, deque
import re
from urllib.parse import urlsplit


def audit(d):
    out=Report()
    start=url(d["start"])
    nodes={}
    links=defaultdict(set)
    titles=defaultdict(list)
    redirects={}
    codes={}
    for p in rows(d,"pages",limit=20000):
        u=url(p["url"])
        check(u not in nodes,"Duplicate crawl URL.")
        nodes[u]=p
        code=number(p["status"],integer=True,minimum=100)
        check(code<=599,"Invalid HTTP status.")
        codes[u]=code
        if code in (301,302,303,307,308) and p.get("location"):
            redirects[u]=url(p["location"])
            links[u].add(redirects[u])
        if code==200:
            links[u].update(url(x) for x in strings(p.get("links",[])))
    check(start in nodes,"Provide the entry URL in pages.")
    reachable={start}
    queue=deque([start])
    while queue:
        page=queue.popleft()
        for target in links[page]:
            if target not in reachable and target in nodes:
                reachable.add(target)
                queue.append(target)
    complete=flag(d.get("complete_links",False))
    if complete:
        check(all("links" in p for u,p in nodes.items() if codes[u]==200),"All successful pages need complete links arrays.")
    for u,p in sorted(nodes.items()):
        status=codes[u]
        wanted=flag(p.get("target",False))
        blocked=flag(p["blocked"]) if "blocked" in p else None
        index_rules=set(re.split(r"[\s,]+",str(p.get("robots","")).casefold()))
        noindex=bool(index_rules & {"none","noindex"})
        canon=sorted(set(url(x) for x in strings(p.get("canonical",[]))))
        inmap=flag(p.get("sitemap",False))
        if status>=400:
            out.add("bad" if wanted or inmap or status>=500 else "error",u,status=status)
        if u in redirects:
            path=[u]
            while path[-1] in redirects:
                nxt=redirects[path[-1]]
                if nxt in path:
                    out.add("cycle",u,path=path+[nxt])
                    break
                path.append(nxt)
                if len(path)>20:
                    out.add("chain",u,path=path)
                    break
            else:
                if len(path)>2:
                    out.add("chain",u,path=path)
                if path[-1] not in nodes:
                    out.add("unknown_dest",u,target=path[-1])
                elif codes[path[-1]]>=400:
                    out.add("dead_dest",u,target=path[-1],status=codes[path[-1]])
        elif status in (301,302,303,307,308):
            out.add("location",u,status=status)
        if blocked and noindex:
            out.add("hidden",u)
        elif blocked and wanted:
            out.add("blocked",u)
        elif noindex and wanted:
            out.add("noindex",u)
        if inmap and (status!=200 or blocked or noindex or (canon and canon!=[u])):
            out.add("sitemap",u,status=status,canonical=canon,noindex=noindex)
        if len(canon)>1:
            out.add("multiple",u,targets=canon)
        for c in canon:
            if c==u:
                continue
            if c not in nodes:
                out.add("unknown_dest",u,target=c)
                continue
            target=nodes[c]
            if codes[c]!=200 or target.get("blocked") or re.search(r"\b(?:noindex|none)\b",str(target.get("robots","")),re.I):
                out.add("canonical_target",u,target=c,status=codes[c])
            elif any(url(x)!=c for x in strings(target.get("canonical",[]))):
                out.add("canonical_chain",u,target=c)
        if status==200:
            if p.get("title"):
                if not noindex and not blocked and (not canon or canon==[u]):
                    titles[norm(p["title"])].append(u)
            elif "title" in p and wanted:
                out.add("title",u)
            if wanted and complete and u not in reachable:
                out.add("unlinked",u,start=start)
            broken=sorted(x for x in links[u] if codes.get(x,0)>=400)
            if broken:
                out.add("broken",u,count=len(broken),examples=broken[:5])
            if "rendered" in p:
                r=p["rendered"]
                if "canonical" in r and "canonical" in p and sorted(set(url(x) for x in strings(r["canonical"])))!=canon:
                    out.add("js_canonical",u,initial=canon,rendered=r["canonical"])
                if "text_chars" in r and "text_chars" in p and number(p["text_chars"])==0 and number(r["text_chars"])>0:
                    out.add("js_only",u,rendered_chars=r["text_chars"])
        out.table.append(dict(url=u,status=status,canonical=canon,blocked=blocked,
                       noindex=noindex if "robots" in p else None,reachable=u in reachable if complete else None))
    for title,paths in titles.items():
        if len(paths)>1:
            out.add("duplicates",paths[0],count=len(paths),examples=paths[:4])
    return out.result(start=start,pages=len(nodes),redirects=len(redirects),link_coverage=complete,
                      errors=sum(c>=400 for c in codes.values()))


if __name__=="__main__":
    cli(TITLE, audit, RULES)
