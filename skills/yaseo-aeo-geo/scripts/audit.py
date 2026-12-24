"""yaSEO AI Visibility • offline evidence checks."""
from core import (Report, check, choice, cli, day, flag, norm, number, ratio, rows, strings, text, url, windows)

TITLE="yaSEO AI Visibility"
RULES={
    "facts": ("priority", "Verify each reported error against a primary source and identify the claim to correct.", "Porównaj każdy zgłoszony błąd ze źródłem pierwotnym i wskaż twierdzenie do korekty."),
    "err": ("missing", "Exclude failed attempts from appearance rates. Record the error and retry separately.", "Pomiń błędne próby w obliczeniach. Zapisz błąd i powtórz osobno."),
    "none": ("info", "No AI answer appeared on these completed checks. Keep this separate from an answer without the brand.", "W tych zakończonych próbach nie pojawiła się odpowiedź AI. Oddziel je od braku marki w odpowiedzi."),
    "few": ("review", "Repeat the same prompt independently before generalizing this sample.", "Powtórz to samo pytanie w niezależnych próbach przed wyciągnięciem wniosków."),
    "absent": ("missing", "The source list is missing for some answers. Citation status is unknown for those runs.", "W części prób brakuje listy źródeł. Nie znamy statusu cytowania."),
    "mention": ("review", "Check aliases and the intent before interpreting the absence of the name.", "Zweryfikuj warianty nazwy i intencję przed oceną braku wzmianki."),
    "citation": ("review", "Review cited competitors and see which factual claims your page can support directly.", "Sprawdź cytowane źródła i ustal, które twierdzenia może udokumentować Twoja strona."),
    "split": ("review", "Mentions and citations diverge. Inspect the exact claim and the source it links to.", "Wzmianki i cytowania się różnią. Sprawdź konkretne twierdzenie i przypisane źródło."),
    "sample": ("info", "Review both denominators. These figures describe only the observed answers.", "Sprawdź oba mianowniki. Wyniki opisują wyłącznie badane odpowiedzi."),
}


from collections import defaultdict, Counter
from urllib.parse import urlsplit
import re


def host(value):
    name=text(value).lower().rstrip(".")
    check("." in name and not re.search(r"[\s/:@?#]",name),"Use bare, verified domain names.")
    ascii_name=name.encode("idna").decode("ascii")
    check(all(re.fullmatch(r"[a-z0-9][a-z0-9-]*",label) for label in ascii_name.split(".")),"Invalid domain name.")
    return ascii_name


def audit(d):
    out=Report()
    aliases=[norm(x) for x in strings(d["aliases"])]
    domains={host(x) for x in strings(d["domains"])}
    check(aliases and domains,"Supply reviewed aliases and owned domains.")
    patterns=[re.compile(r"(?<!\w)"+re.escape(x)+r"(?!\w)") for x in aliases]
    cohorts=defaultdict(list)
    seen=set()
    for r in rows(d,"observations",limit=5000):
        group=tuple(text(r[k]) for k in ("engine","surface","locale","market","wave","prompt_id"))
        key=group+(text(r["run_id"]),)
        check(key not in seen,"Duplicate run ID in the same cohort.")
        seen.add(key)
        stamp=day(r["date"]).isoformat()
        state=choice(r["state"],["answer","no_answer","error"])
        entry=dict(state=state,date=stamp,run_id=key[-1])
        if state=="answer":
            answer=norm(r["answer"])
            entry["mentioned"]=any(p.search(answer) for p in patterns)
            if r.get("citations") is not None:
                hosts=sorted({host(urlsplit(url(x)).hostname) for x in strings(r["citations"])})
                owned=[h for h in hosts if any(h==x or h.endswith("."+x) for x in domains)]
                entry.update(cited=bool(owned),sources=hosts)
            if r.get("accuracy") is not None:
                entry["accuracy"]=choice(r["accuracy"],["correct","incorrect","unverified"])
        cohorts[group].append(entry)
    for group,entries in sorted(cohorts.items()):
        label=" / ".join(group)
        answers=[e for e in entries if e["state"]=="answer"]
        citations=[e for e in answers if "cited" in e]
        counts=Counter(e["state"] for e in entries)
        mentioned=sum(e["mentioned"] for e in answers)
        cited=sum(e["cited"] for e in citations)
        wrong=[e["run_id"] for e in answers if e.get("accuracy")=="incorrect"]
        sources=Counter(h for e in citations for h in e["sources"])
        rec=dict(zip(("engine","surface","locale","market","wave","prompt_id"),group))
        rec.update(runs=len(entries),errors=counts["error"],no_answer=counts["no_answer"],answers=len(answers),
                   answer_rate=ratio(len(answers),len(entries)-counts["error"]),
                   mentions=mentioned,mention_rate=ratio(mentioned,len(answers)),
                   citation_lists=len(citations),cited_answers=cited,citation_rate=ratio(cited,len(citations)),
                   top_sources=sorted(sources.items(),key=lambda x:(-x[1],x[0]))[:10],observations=entries)
        out.table.append(rec)
        if wrong:
            out.add("facts",label,run_ids=wrong[:10])
        if counts["error"]:
            out.add("err",label,failed=counts["error"])
        if counts["no_answer"]:
            out.add("none",label,no_answer=counts["no_answer"])
        if len(answers)<3:
            out.add("few",label,answers=len(answers))
        if len(citations)<len(answers):
            out.add("absent",label,missing_lists=len(answers)-len(citations))
        if answers and not mentioned:
            out.add("mention",label,answers=len(answers))
        if citations and not cited:
            out.add("citation",label,checked=len(citations))
        if any(e["mentioned"]!=e["cited"] for e in citations):
            out.add("split",label)
        if answers:
            out.add("sample",label,mentions=mentioned,answers=len(answers),cited=cited,checked_lists=len(citations))
    return out.result(observed_runs=len(seen),cohorts=len(cohorts),domains=sorted(domains))


if __name__=="__main__":
    cli(TITLE, audit, RULES)
