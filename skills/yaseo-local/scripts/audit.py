"""yaSEO Local SEO • offline evidence checks."""
from core import (Report, check, choice, cli, day, flag, norm, number, ratio, rows, strings, text, url, windows)

TITLE="yaSEO Local SEO"
RULES={
    "eligibility": ("priority", "Verify eligibility through real in-person customer contact before recommending a listing.", "Przed zaleceniem wizytówki potwierdź bezpośrednią obsługę klientów."),
    "address": ("missing", "Confirm the actual public location and staffed opening hours.", "Potwierdź faktyczną lokalizację i godziny obsługi na miejscu."),
    "area": ("missing", "Confirm where the business actually serves customers.", "Potwierdź rzeczywisty obszar obsługi klientów."),
    "name": ("missing", "Verify the real-world business name against public signage or materials.", "Ustal faktyczną nazwę na podstawie oznakowania lub materiałów firmy."),
    "privacy": ("priority", "Review public address exposure for a service-area business. Keep the private location out of the report.", "Sprawdź widoczność adresu firmy dojeżdżającej do klienta. Pomiń prywatną lokalizację w raporcie."),
    "conflict": ("review", "Compare the conflicting fields with the owner-confirmed source. Check formatting and redirects before editing.", "Porównaj rozbieżności z potwierdzonymi danymi. Przed edycją sprawdź format i przekierowania."),
    "unknown": ("missing", "These fields could not be compared. Confirm their public values and relevance.", "Nie udało się porównać tych pól. Potwierdź ich publiczne wartości i przydatność."),
    "landing": ("review", "Check the profile link, redirect chain and correct branch destination.", "Sprawdź link z wizytówki, przekierowania i docelową stronę oddziału."),
    "down": ("review", "Review changes in listing activity by metric. Verify seasonality and actual customer outcomes.", "Sprawdź zmiany aktywności według metryki. Zweryfikuj sezonowość i rzeczywiste efekty."),
    "shared": ("priority", "One listing ID occurs at several branches. Verify ownership and mapping before any action.", "Identyfikator wizytówki występuje przy kilku oddziałach. Zweryfikuj własność i powiązania."),
}


from collections import defaultdict
import re


def same(field, x, y):
    if field=="phone":
        def digits(v):
            n=re.sub(r"[\s().-]","",text(v))
            check(re.fullmatch(r"\+?[0-9]{5,18}",n),"Use a public phone number without extensions.")
            return n[2:] if n.startswith("00") else n.lstrip("+")
        return digits(x)==digits(y)
    if field=="website":
        return url(x)==url(y)
    if field=="hours":
        def schedule(v):
            check(isinstance(v,dict) and set(v)==set("mo tu we th fr sa su".split()),"Use all seven weekdays for normal hours.")
            return {k:norm(val) for k,val in v.items()}
        return schedule(x)==schedule(y)
    return norm(x)==norm(y)


def audit(d):
    out=Report()
    seen=set()
    names=defaultdict(set)
    sources=set()
    for b in rows(d,"locations"):
        key=text(b["id"])
        check(key not in seen,"Duplicate location ID.")
        seen.add(key)
        kind=choice(b["type"],["storefront","service_area","hybrid","online","unknown"])
        baseline=b["verified"]
        check(isinstance(baseline,dict),"Provide confirmed public details.")
        if kind in ("online","unknown"):
            out.add("eligibility",key,model=kind)
        if kind=="service_area":
            check(not baseline.get("address"),"Omit private addresses for service-area businesses.")
        if kind in ("storefront","hybrid") and not baseline.get("address"):
            out.add("address",key)
        if kind in ("hybrid","service_area") and not b.get("areas"):
            out.add("area",key)
        if not baseline.get("name"):
            out.add("name",key)
        required=["name","phone","website"]
        if kind in ("storefront","hybrid"):
            required.append("address")
        for source in rows(b,"sources"):
            label=text(source["source"])
            check((key,label) not in sources,"Use one row per source and location.")
            sources.add((key,label))
            if kind=="service_area" and (flag(source.get("address_visible",False)) or source.get("address")):
                out.add("privacy",key,source=label)
            if source.get("listing_id"):
                names[text(source["listing_id"])].add(key)
            diff=[]
            unavailable=[]
            for field in ("name","phone","website","hours","address","category"):
                if field=="address" and kind=="service_area":
                    continue
                if field not in baseline or baseline[field] is None or field not in source or source[field] is None:
                    if field in required or (field in baseline and baseline[field] is not None):
                        unavailable.append(field)
                    continue
                if not same(field,baseline[field],source[field]):
                    diff.append(field)
            if diff:
                out.add("conflict",key,source=label,fields=diff)
            if unavailable:
                out.add("unknown",key,source=label,fields=unavailable)
            if "website_status" in source and number(source["website_status"],integer=True)!=200:
                out.add("landing",key,source=label,status=source["website_status"])
            out.table.append(dict(location=key,source=label,conflicts=diff,unverified=unavailable))
        if "performance" in b:
            perf=b["performance"]
            days=windows(perf)
            fields=("calls","website_clicks","directions","views")
            for metric in fields:
                old=perf["previous"].get(metric)
                new=perf["current"].get(metric)
                if old is None or new is None:
                    continue
                old,new=number(old,integer=True),number(new,integer=True)
                out.table.append(dict(location=key,metric=metric,before=old,after=new,delta=new-old,
                                      change=ratio(new-old,old),days=days,periods=[perf["before"],perf["after"]]))
                if new<old:
                    out.add("down",key,metric=metric,before=old,after=new)
    for keys in names.values():
        if len(keys)>1:
            out.add("shared"," / ".join(sorted(keys)),locations=len(keys))
    return out.result(locations=len(seen),sources=len(sources),checks="public_fields")


if __name__=="__main__":
    cli(TITLE, audit, RULES)
