"""yaSEO International SEO • offline evidence checks."""
from core import (Report, check, choice, cli, day, flag, norm, number, ratio, rows, strings, text, url, windows)

TITLE="yaSEO International SEO"
RULES={
    "code": ("priority", "Check the language, optional script and region codes against current supported values.", "Sprawdź kod języka, opcjonalny skrypt i region na aktualnej liście."),
    "absolute": ("priority", "Use a fully qualified URL without a fragment for this alternate.", "Podaj pełny URL wersji językowej bez fragmentu."),
    "duplicate": ("info", "Remove redundant entries after checking the annotation source.", "Po sprawdzeniu źródła usuń powielone wpisy."),
    "conflict": ("priority", "More than one target is assigned to this locale. Verify the intended destination.", "Jedna wersja językowa prowadzi do kilku celów. Ustal właściwy."),
    "self": ("priority", "Include the current page with its own intended language tag.", "Dodaj odwołanie do tej strony z jej własnym kodem języka."),
    "incomplete": ("review", "Some expected equivalents are missing. Confirm which pairs should be linked.", "Brakuje oczekiwanych odpowiedników. Zweryfikuj właściwe pary."),
    "http": ("priority", "Check the status and use a successful final destination.", "Sprawdź status i podaj działający adres docelowy."),
    "unchecked": ("missing", "Verify the HTTP response for this destination.", "Potwierdź kod HTTP podstrony."),
    "access": ("priority", "Check crawl access and indexing directives before using the alternate.", "Sprawdź dostęp i dyrektywy indeksacji przed wskazaniem tej wersji."),
    "canonical": ("review", "Review language and canonical alignment. Same-language regional duplicates may be deliberate.", "Zweryfikuj zgodność języka z kanonicznym URL. Duplikaty regionalne mogą być celowe."),
    "language": ("review", "Compare the declared language with the main visible content and target locale.", "Porównaj deklarowany język z główną treścią i celem strony."),
    "external": ("missing", "The destination is outside this sample. Verify its response and return annotation.", "Cel jest poza próbką. Sprawdź odpowiedź i powiązanie zwrotne."),
    "intent": ("priority", "These pages belong to different intent clusters. Confirm genuine equivalents.", "Te adresy należą do różnych grup tematycznych. Sprawdź ich równoważność."),
    "mapping": ("review", "Check whether this language label intentionally points to a different locale.", "Sprawdź, czy kod języka celowo wskazuje inną wersję."),
    "return": ("priority", "Verify the missing reciprocal annotation on the target page.", "Sprawdź brakujące odwołanie zwrotne na stronie docelowej."),
}


from collections import defaultdict
from pathlib import Path
import json
import re

CODES={k:set(v) for k,v in json.loads((Path(__file__).resolve().parents[1]/"references"/"codes.json").read_text()).items()}


def locale(tag):
    parts=text(tag).lower().split("-")
    if parts==["x","default"]:
        return True
    if not parts or parts.pop(0) not in CODES["language"]:
        return False
    if parts and len(parts[0])==4:
        if parts.pop(0) not in CODES["script"]:
            return False
    return not parts or (len(parts)==1 and parts[0] in CODES["region"])


def audit(d):
    out=Report()
    nodes={}
    graph={}
    groups=defaultdict(list)
    for p in rows(d,"pages",limit=10000):
        u=url(p["url"])
        check(u not in nodes,"Duplicate page. Check annotation methods separately.")
        lang=text(p["locale"]).lower()
        check(locale(lang),"Verify the intended locale against the supported code list.")
        group=text(p["cluster"])
        groups[group].append((lang,u))
        nodes[u]=(lang,group,p)
        mapping=defaultdict(set)
        for link in rows(p,"alternates",optional=True,limit=500):
            tag=text(link["lang"]).lower()
            href=text(link["href"])
            if not locale(tag):
                out.add("code",u,lang=tag)
                continue
            if not re.match(r"^https?://",href,re.I) or "#" in href:
                out.add("absolute",u,lang=tag)
                continue
            target=url(href)
            if target in mapping[tag]:
                out.add("duplicate",u,lang=tag)
            mapping[tag].add(target)
        graph[u]=mapping
    for group,entries in groups.items():
        check(len(entries)<=500,"Split overly large clusters.")
        expected=defaultdict(set)
        for lang,u in entries:
            expected[lang].add(u)
        for tag,targets in expected.items():
            if len(targets)>1:
                out.add("conflict",group,lang=tag,targets=sorted(targets))
        for lang,u in entries:
            p=nodes[u][2]
            mapping=graph[u]
            if lang!="x-default" and u not in mapping.get(lang,set()):
                out.add("self",u,lang=lang)
            missing=[t for t,targets in expected.items() if t not in ("x-default",lang) and not targets.intersection(mapping.get(t,set()))]
            if missing:
                out.add("incomplete",u,languages=sorted(missing))
            if "status" in p:
                status=number(p["status"],integer=True,minimum=100)
                check(status<=599,"Invalid status.")
                if status!=200:
                    out.add("http",u,status=status)
            else:
                out.add("unchecked",u)
            if flag(p.get("blocked",False)) or re.search(r"\b(?:noindex|none)\b",str(p.get("robots","")),re.I):
                out.add("access",u)
            canon=set(url(x) for x in strings(p.get("canonical",[])))
            if canon and canon!={u}:
                out.add("canonical",u,targets=sorted(canon))
            if p.get("html_lang") and lang!="x-default" and text(p["html_lang"]).lower().split("-")[0]!=lang.split("-")[0]:
                out.add("language",u,html_lang=p["html_lang"],expected=lang)
            for tag,targets in sorted(mapping.items()):
                if len(targets)>1:
                    out.add("conflict",u,lang=tag,targets=sorted(targets))
                for v in sorted(targets):
                    if v not in nodes:
                        out.add("external",u,target=v,lang=tag)
                        continue
                    target_lang,target_group,_=nodes[v]
                    if target_group!=group:
                        out.add("intent",u,target=v)
                    elif tag!="x-default" and target_lang!=tag:
                        out.add("mapping",u,lang=tag,target=v,intended=target_lang)
                    if u!=v and u not in graph[v].get(lang,set()):
                        out.add("return",u,target=v,expected_back_as=lang)
            out.table.append(dict(url=u,locale=lang,cluster=group,
                                  annotations={k:sorted(v) for k,v in mapping.items()},missing=missing))
    return out.result(pages=len(nodes),clusters=len(groups),method=d.get("method","unspecified"))


if __name__=="__main__":
    cli(TITLE, audit, RULES)
