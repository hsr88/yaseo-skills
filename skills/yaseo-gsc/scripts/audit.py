"""yaSEO Search Console • offline evidence checks."""
from core import (Report, check, choice, cli, day, flag, norm, number, ratio, rows, strings, text, url, windows)

TITLE="yaSEO Search Console"
RULES={
    "limited": ("missing", "The export is partial. Check totals and coverage before prioritizing missing rows.", "Eksport jest częściowy. Zweryfikuj sumy i kompletność wierszy."),
    "weekdays": ("review", "The windows can have a different weekday mix. Check seasonality.", "Okresy mogą mieć inny rozkład dni tygodnia. Sprawdź sezonowość."),
    "only": ("missing", "One period has no row. Verify coverage before calling this a gain or loss.", "Wiersza brakuje w jednym okresie. Sprawdź kompletność przed oceną zmiany."),
    "zero": ("missing", "A denominator is zero. CTR cannot be compared.", "Brakuje mianownika do porównania CTR."),
    "thin": ("review", "The sample is below the chosen review threshold. Extend the observation period.", "Próba poniżej przyjętego progu. Wydłuż okres obserwacji."),
    "rate": ("priority", "The CTR component accounts for more of the loss. Check the SERP, ranking mix and snippet for matching queries.", "Większa część straty przypada na CTR. Sprawdź wyniki, pozycje i opis przy tych samych frazach."),
    "reach": ("priority", "Visibility accounts for at least half the loss. Check search demand, coverage, ranking and seasonality.", "Co najmniej połowa straty przypada na zmianę wyświetleń. Sprawdź popyt, indeksację, pozycje i sezonowość."),
    "up": ("info", "Clicks increased. Confirm that valuable visits also improved before copying this tactic.", "Przybyło kliknięć. Sprawdź jakość wizyt przed powieleniem rozwiązania."),
    "mixed": ("review", "Stable clicks mask a decline in CTR. Check changes in query mix.", "Stabilne kliknięcia maskują spadek CTR. Sprawdź strukturę zapytań."),
}


def audit(d):
    out=Report()
    days=windows(d)
    prop=text(d["property"])
    dim=choice(d["dimension"],["query","page","country","device","total"])
    scope=text(d["scope"])
    minimum=number(d.get("min_impressions",100),integer=True,minimum=1)
    groups={}
    for r in rows(d,"rows",limit=100000):
        period=choice(r["period"],["before","after"])
        key=url(r["key"]) if dim=="page" else text(r["key"])
        if dim=="total":
            check(key=="total","Use key=total for property totals.")
        check(period not in groups.setdefault(key,{}),"Duplicate period and key. Use a single dimension and fixed filters.")
        c=number(r["clicks"],"clicks",integer=True)
        i=number(r["impressions"],"impressions",integer=True)
        check(i>0 or c==0,"Clicks without recorded impressions need a separate check.")
        p=number(r["position"],"position",minimum=1) if r.get("position") is not None else None
        groups[key][period]=dict(clicks=c,impressions=i,ctr=ratio(c,i),position=p)
    if flag(d.get("partial",False)):
        out.add("limited",prop)
    if days%7:
        out.add("weekdays",prop,days=days)
    for k,periods in sorted(groups.items()):
        rec=dict(key=k,**periods)
        out.table.append(rec)
        if len(periods)<2:
            out.add("only",k,observed=list(periods))
            continue
        a,b=periods["before"],periods["after"]
        delta=b["clicks"]-a["clicks"]
        rec["delta_clicks"]=delta
        rec["relative_click_change"]=ratio(delta,a["clicks"])
        if not a["impressions"] or not b["impressions"]:
            out.add("zero",k,delta_clicks=delta)
            continue
        actual=a["clicks"]/a["impressions"]
        exposure=(b["impressions"]-a["impressions"])*actual
        rate=delta-exposure
        rec.update(exposure_term=round(exposure,4),ctr_term=round(rate,4),
                   ctr_delta_pp=round(100*(b["clicks"]/b["impressions"]-actual),4))
        if min(a["impressions"],b["impressions"])<minimum:
            out.add("thin",k,delta_clicks=delta,minimum=minimum)
            continue
        if a["position"] is not None and b["position"] is not None:
            rec["position_delta"]=round(b["position"]-a["position"],4)
        if delta<0:
            tag="rate" if rate<exposure else "reach"
            out.add(tag,k,delta_clicks=delta,impressions_term=round(exposure,2),ctr_term=round(rate,2),
                    ctr_delta_pp=rec["ctr_delta_pp"],position_delta=rec.get("position_delta"))
        elif delta>0:
            out.add("up",k,delta_clicks=delta)
        elif rate<0:
            out.add("mixed",k,ctr_delta_pp=rec["ctr_delta_pp"])
    out.items.sort(key=lambda i:i["evidence"].get("delta_clicks",0))
    return out.result(property=prop,dimension=dim,scope=scope,before=d["before"],after=d["after"],days=days,
                      observed_keys=len(groups),paired=sum(len(v)==2 for v in groups.values()),partial=d.get("partial",False))


if __name__=="__main__":
    cli(TITLE, audit, RULES)
