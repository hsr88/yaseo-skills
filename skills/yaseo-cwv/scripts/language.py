"""Report strings only. Choose the output language from the conversation, never from measurements."""
from collections import Counter
import json
import re
from string import Formatter


# English, Polish. Other locales use a temporary, report-specific dictionary.
MESSAGES = {
    "good": ("Good",
        "dobry"),
    "improve": ("Needs improvement",
        "do poprawy"),
    "poor": ("Poor",
        "słaby"),
    "missing": ("No data",
        "brak danych"),
    "origin": ("Origin (scheme, host and port)",
        "cały host z protokołem i portem (origin)"),
    "url": ("Individual URL",
        "pojedynczy URL"),
    "group": ("URL group",
        "grupa adresów"),
    "mobile": ("Mobile",
        "telefon"),
    "desktop": ("Desktop",
        "komputer"),
    "tablet": ("Tablet",
        "tablet"),
    "unknown": ("Unknown device",
        "nieznane urządzenie"),
    "all": ("All devices",
        "wszystkie urządzenia"),
    "field": ("Field",
        "Użytkownicy"),
    "lab": ("Lab",
        "Laboratorium"),
    "interaction_ms": ("Click test",
        "Test kliknięcia"),
    "longest_task_ms": ("Longest task",
        "Najdłuższe zadanie"),
    "shifted": ("Shifted element",
        "Przesunięty element"),
    "event": ("Event",
        "Zdarzenie"),
    "loading": ("Loading",
        "Ładowanie"),
    "priority": ("Priority",
        "Priorytet"),
    "interaction_target": ("Interaction target",
        "Cel interakcji"),
    "resourceLoadDelay": ("Resource load delay",
        "oczekiwanie na zasób"),
    "resourceLoadDuration": ("Resource load duration",
        "pobieranie zasobu"),
    "elementRenderDelay": ("Element render delay",
        "oczekiwanie na render"),
    "no_assessment": ("No field assessment",
        "Brak oceny terenowej"),
    "pass": ("Thresholds met",
        "Progi spełnione"),
    "fail": ("Thresholds not met",
        "Progi niespełnione"),
    "incomplete": ("Incomplete p75 data",
        "Niepełne dane p75"),
    "inp_rule": ("PSI rule for insufficient INP data",
        "reguła PSI przy braku próby INP"),
    "no_field": ("No field data",
        "Brak danych użytkowników"),
    "get_field": ("Check URL-level CrUX or your own real user monitoring for a full period.",
        "Sprawdź CrUX dla URL lub własny RUM za pełny okres."),
    "verify_field": ("Report p75, device, scope and dates. Never substitute TBT for INP.",
        "Podaj p75, urządzenie, zakres i daty. Nie zastępuj INP przez TBT."),
    "group_result": ("Aggregate result",
        "Wynik zbiorczy"),
    "check_group": ("Isolate the page or template and examine it separately.",
        "Wyodrębnij badany adres albo szablon i sprawdź go oddzielnie."),
    "verify_group": ("Confirm the issue on representative URLs.",
        "Potwierdź problem na reprezentatywnych adresach."),
    "partial": ("Incomplete sample",
        "Niepełna próbka"),
    "check_partial": ("Determine which metrics are missing and whether the export was filtered.",
        "Ustal, których metryk nie zmierzono i czy eksport był filtrowany."),
    "verify_partial": ("Check the complete source response. Keep missing values distinct from zero.",
        "Sprawdź pełną odpowiedź źródła. Nie uzupełniaj zerami."),
    "lab_signal": ("Lab signal",
        "Sygnał z laboratorium"),
    "tbt_signal": ("TBT signal",
        "Sygnał TBT"),
    "ttfb_check": ("Measure redirects and TTFB for both cache hits and misses.",
        "Zmierz przekierowania i TTFB dla trafienia oraz chybienia w cache."),
    "discovery": ("Check when the browser discovers the LCP image in the HTML. If it is lazy-loaded, try requesting it earlier.",
        "Sprawdź w HTML, kiedy przeglądarka odkrywa obraz LCP. Jeśli jest ładowany leniwie, przetestuj wcześniejsze pobranie."),
    "transfer": ("Compare the downloaded image dimensions with its display size. Check srcset, sizes and compression.",
        "Porównaj rozmiar pobranego obrazu z wymiarem wyświetlanym. Sprawdź srcset, sizes i kompresję."),
    "render": ("Check for blocking CSS, fonts and JavaScript delays after the resource arrives.",
        "Sprawdź blokujący CSS, fonty i oczekiwanie na JS po pobraniu zasobu."),
    "locate": ("Identify the LCP element and its timeline in DevTools. Isolate network and rendering costs.",
        "Znajdź element LCP i jego oś czasu w DevTools. Izoluj osobno sieć i render."),
    "conflict": ("Lab LCP is good. Check whether the test represents the actual device, network, cache state and LCP element.",
        "W laboratorium LCP mieści się w dobrym zakresie. Sprawdź najpierw reprezentatywność urządzenia, sieci, cache i elementu LCP."),
    "lazy": ("The LCP candidate uses loading=lazy. Test a change on that image alone.",
        "Kandydat LCP ma loading=lazy. Przetestuj zmianę tylko na tym obrazie."),
    "verify_lcp": ("Compare the same view and phase under the same test profile. Check if the LCP element changed.",
        "Porównaj ten sam widok i fazę przy identycznym profilu. Sprawdź, czy element LCP się zmienił."),
    "check_inp": ("Reproduce the slow interaction. Separate input delay, processing time and presentation delay.",
        "Odtwórz wolną interakcję. Oddziel czekanie na obsługę, czas kodu i render następnej klatki."),
    "verify_inp": ("Repeat the same action after the change. Check p75 INP and confirm the control works.",
        "Powtórz tę samą czynność po zmianie. Sprawdź też p75 INP i poprawność działania kontrolki."),
    "check_cls": ("Reproduce the largest cluster of layout shifts. Check content inserted above the shifted node, font loading and reserved space.",
        "Odtwórz największą serię przesunięć. Sprawdź element dodany nad przesuniętym węzłem, fonty i rezerwację miejsca."),
    "verify_cls": ("Repeat the scenario, including scrolling and different viewport widths.",
        "Powtórz ten sam scenariusz, sprawdź również przewijanie i różne szerokości."),
    "increase": ("{scope} · {metric} increase {amount}",
        "{scope} · wzrost {metric} {amount}"),
    "repeat": ("Repeat the series using the same profile. Check variability and trace differences before rolling out.",
        "Powtórz serię w tym samym profilu. Sprawdź rozrzut i różnice w śladzie przed decyzją o wdrożeniu."),
    "dates": ("Check dates, traffic mix and template changes. This increase alone cannot establish the cause.",
        "Sprawdź daty, skład ruchu i zmiany w szablonie. Ten wzrost sam nie ustala przyczyny."),
    "tradeoff": ("Check whether improving one metric made others worse.",
        "Sprawdź, czy korzyść w jednej metryce nie pogorszyła pozostałych."),
    "no_change": ("No clear reason to change code",
        "Brak wyraźnego sygnału do zmiany kodu"),
    "baseline": ("Keep this baseline and check coverage of high-traffic templates.",
        "Zachowaj punkt odniesienia i sprawdź pokrycie najbardziej obciążonych szablonów."),
    "retest": ("Retest after deployment. One page cannot represent the entire site.",
        "Powtórz test po wdrożeniu. Wynik jednej strony nie opisuje całego serwisu."),
    "no_regression": ("No regressions among comparable results",
        "Brak pogorszeń w dostępnych parach"),
    "coverage": ("Check how well the pages represent the site and review key interactions.",
        "Sprawdź reprezentatywność stron i wyniki kluczowych interakcji."),
    "save": ("Keep this measurement and repeat after the next release.",
        "Zachowaj ten pomiar i powtórz po następnym wdrożeniu."),
    "unknown_device": ("Confirm the missing device profile before interpreting the results.",
        "Nieznany profil urządzenia. Potwierdź go przed interpretacją."),
    "query": ("The report omits URL parameters.",
        "W raporcie pominięto parametry adresu."),
    "no_dates": ("Dates unavailable",
        "brak dat w źródle"),
    "inp_notice": ("With an insufficient INP sample, PSI evaluates LCP and CLS. INP remains unknown.",
        "Przy założeniu zbyt małej próby INP ocena PSI obejmuje LCP i CLS. INP pozostaje nieznane."),
    "scope_notice": ("These results describe a group or origin. Avoid drawing conclusions about an individual page.",
        "Zakres zbiorczy. Nie przypisuj jego wyniku pojedynczej podstronie."),
    "provider": ("Thresholds use the supplied p75 values. Retain the status assigned by the provider.",
        "Ocena progów z dostarczonych p75. Nie zastępuje statusu nadanego przez dostawcę."),
    "metric": ("Metric",
        "Metryka"),
    "result": ("Result",
        "Wynik"),
    "good_limit": ("Good up to",
        "Dobry wynik do"),
    "status": ("Rating",
        "Ocena"),
    "single": ("Only one lab run is available. Repeat under the same conditions.",
        "Dostępny jest jeden przebieg laboratoryjny. Powtórz pomiar w tych samych warunkach."),
    "unknown_profile": ("Unknown test profile",
        "Nieznany profil"),
    "profile": ("Median and range across runs. Use for diagnosis.",
        "Mediana i zakres przebiegów. To dane diagnostyczne."),
    "measurement": ("Measurement",
        "Pomiar"),
    "median": ("Median",
        "Mediana"),
    "min": ("Min.",
        "Min."),
    "max": ("Max.",
        "Maks."),
    "breakdown": ("LCP breakdown",
        "Rozkład LCP"),
    "shares": ("Runs with a breakdown — {n}. Median shares may not sum to 100%.",
        "Mediana udziałów z {n} pomiarów. Mediany nie muszą sumować się do 100%."),
    "phase": ("Phase",
        "Faza"),
    "duration": ("Median duration",
        "Mediana czasu"),
    "share": ("Share",
        "Udział"),
    "clues": ("Observations from test runs",
        "Ślady z przebiegów"),
    "shift_note": ("A shifted element can be a symptom of changes elsewhere in the layout.",
        "Przesunięty element może być skutkiem zmiany układu."),
    "type": ("Type",
        "Rodzaj"),
    "observation": ("Observation",
        "Obserwacja"),
    "compare": ("Before and after",
        "Przed i po"),
    "direction": ("Change = after − before. Lower values are better for these metrics.",
        "Zmiana = po − przed. W tych metrykach spadek wartości jest korzystny."),
    "period": ("The previous field period covers {dates}.",
        "Poprzedni okres dla użytkowników obejmuje {dates}."),
    "scope": ("Scope",
        "Zakres"),
    "before": ("Before",
        "Przed"),
    "after": ("After",
        "Po"),
    "change": ("Change",
        "Zmiana"),
    "note": ("Note",
        "Uwaga"),
    "phase_changes": ("Changes in LCP phase durations",
        "Zmiana czasu poszczególnych faz LCP"),
    "phase_note": ("These are lab medians. Check whether both measurements refer to the same element.",
        "Porównanie median laboratoryjnych. Sprawdź, czy oba pomiary dotyczą tego samego elementu."),
    "actions": ("What to check first",
        "Co sprawdzić w pierwszej kolejności"),
    "action_note": ("Verify these hypotheses against the performance trace and source code.",
        "Zweryfikuj hipotezy w śladzie wydajności i w kodzie strony."),
    "why": ("Reason",
        "Powód"),
    "test": ("Test",
        "Próba"),
    "verify": ("Verification",
        "Sprawdzenie"),
    "mixed": ("Some lab metrics improved ({better}) while others got worse ({worse}). Investigate before expanding the rollout.",
        "W laboratorium część wyników się poprawiła ({better}), a część pogorszyła ({worse}). Wyjaśnij różnice przed rozszerzeniem zmiany."),
    "footer": ("Retest under the same conditions after deployment. For CrUX, check a full 28 days after the change.",
        "Po wdrożeniu ponów pomiar w tych samych warunkach. Dla CrUX sprawdź pełne 28 dni po zmianie."),
    "unpaired": ("{scope} — no matching measurement.",
        "{scope} — brak pary pomiarów."),
    "skip": ("{scope} — comparison skipped ({why}).",
        "{scope} — pominięto porównanie ({why})."),
    "mismatch_device": ("different or unknown devices",
        "inne lub nieznane urządzenie"),
    "mismatch_key": ("different URL or group",
        "inny adres albo grupa"),
    "mismatch_query": ("URL parameters removed",
        "usunięte parametry URL"),
    "mismatch_source": ("different source, scope or segment",
        "inne źródło, zakres lub segment"),
    "mismatch_dates": ("identical or reversed time windows",
        "okna w złej kolejności lub identyczne"),
    "mismatch_profile": ("different or unknown test profile",
        "inny lub nieznany profil testu"),
    "partial_dates": ("Dates are incomplete. Changes are descriptive and cannot establish the effect of a release.",
        "Brak pełnych dat. Różnice opisowe, bez oceny wpływu wdrożenia."),
    "overlap": ("Field periods overlap ({days} days). Avoid attributing the difference to the release.",
        "Okna pomiarów użytkowników nakładają się ({days} dni). Nie przypisuj zmiany wdrożeniu."),
    "uneven": ("Time windows differ in length. Interpret this result with caution.",
        "Okna różnej długości. Traktuj wynik orientacyjnie."),
    "few_phases": ("Few or incomplete LCP breakdowns. Verify the phase timings on a larger sample.",
        "Mało pomiarów z rozkładem LCP lub dane częściowe. Zweryfikuj fazy na większej próbie."),
    "same_element": ("Confirm that the LCP element matches before interpreting phase changes.",
        "Potwierdź zgodność elementów LCP przed interpretacją zmiany poszczególnych faz."),
    "small": ("small or uneven sample",
        "mała lub nierówna próba"),
    "intersect": ("ranges overlap",
        "zakresy nachodzą"),
    "separate": ("ranges do not overlap",
        "zakresy rozłączne"),
    "none": ("No shared metrics to compare.",
        "Brak wspólnych metryk do porównania."),
    "lh_sum": ("Lighthouse phases do not add up to LCP. Check simulated and observed data separately.",
        "Fazy z Lighthouse nie sumują się do LCP. Sprawdź symulację i obserwację oddzielnie."),
    "psi_partial": ("PSI export without INP. Confirm that the sample was insufficient before applying the exception.",
        "Eksport PSI bez INP. Przed zastosowaniem wyjątku sprawdź, czy powodem jest zbyt mała próba."),
    "api_inp": ("Google returned no INP for a full request. An insufficient sample was assumed. Confirm metric availability.",
        "Pełne zapytanie do Google bez wyniku INP. Założono za małą próbę. Potwierdź dostępność tej metryki."),
    "api_field": ("PSI returned no CrUX data. Check CrUX separately.",
        "Odpowiedź PSI bez danych CrUX. Sprawdź CrUX oddzielnie."),
    "probe": ("Local test in a fresh context without CPU or network throttling. The observation window is limited.",
        "Test lokalny. Nowy kontekst, bez ograniczenia CPU i sieci. Obserwacja kończy się po ustalonym czasie."),
    "blocked": ("Only same-origin GET and HEAD requests were allowed. Blocked requests total {n}.",
        "Dozwolono jedynie żądania GET i HEAD w obrębie tego samego origin. Liczba zablokowanych żądań wynosi {n}."),
    "button": ("One button was tested. Missing event duration is unknown. This measurement is separate from p75 INP.",
        "Test jednego przycisku. Brak czasu zdarzenia nie oznacza zera. To nie jest p75 INP."),
}


def placeholders(text):
    if not isinstance(text, str) or not text.strip() or len(text) > 1600 or any(ord(c)<32 for c in text):
        raise ValueError("Expected a non-empty, single-line translation.")
    fields = []
    for _, name, spec, conv in Formatter().parse(text):
        if name is None:
            continue
        if spec or conv or not re.fullmatch(r"[a-z]+", name):
            raise ValueError("Use simple named placeholders only.")
        fields.append(name)
    return Counter(fields)


class Language:
    def __init__(self, tag="en", translations=None, collect=False):
        if not isinstance(tag, str) or not re.fullmatch(r"[A-Za-z]{2,3}(?:-[a-zA-Z0-9]{2,8}){0,3}", tag):
            raise ValueError("Use a language tag such as en, pl-PL, de or zh-Hant.")
        self.tag = tag
        self.base = tag.split("-")[0].lower()
        self.rtl = self.base in {"ar", "fa", "he", "ur", "ps", "dv", "yi", "sd", "ug"}
        self.decimal = "," if self.base in "pl de fr it es pt ru nl cs da sk sv fi tr uk nb hu ro el bg lt lv et hr sl sr ca id vi".split() else "."
        self.catalog = {}
        self.used = {}
        self.collect = collect
        if translations is not None:
            if collect or not isinstance(translations, dict) or translations.get("lang", "").lower() != tag.lower():
                raise ValueError("Translation file and requested language must match.")
            data = translations.get("strings")
            if not isinstance(data, dict):
                raise ValueError("Expected a strings object.")
            for key, text in data.items():
                if key not in MESSAGES or placeholders(text) != placeholders(MESSAGES[key][0]):
                    raise ValueError("Unknown message or changed placeholders for " + str(key)[:48])
            self.catalog = data
            if translations.get("decimal") in [",", "."]:
                self.decimal = translations["decimal"]
        self.custom = translations is not None or self.base not in ("en", "pl")

    def __call__(self, key, **values):
        en, pl = MESSAGES[key]
        if self.collect:
            self.used[key] = en
            text = en
        elif self.custom:
            if key not in self.catalog:
                raise ValueError(f"Missing translation for {key}. Generate --template and supply --translations.")
            text = self.catalog[key]
        else:
            text = pl if self.base == "pl" else en
        return text.format(**values)

    def write_template(self, path):
        # Do not put user data, URLs, selectors, measurements or API credentials into templates.
        bundle = dict(lang=self.tag, decimal=self.decimal, strings=self.used)
        with path.open("x", encoding="utf-8") as file:
            json.dump(bundle, file, ensure_ascii=False, indent=2)

    def source_note(self, text):
        # Keep user notes verbatim. Recognize notes emitted by this and previous yaSEO versions.
        for key in ("lh_sum", "psi_partial", "api_inp", "api_field", "probe", "button"):
            if text in MESSAGES[key]:
                return self(key)
        for template in (*MESSAGES["blocked"],
                         "Ruch HTTP ograniczono do GET/HEAD w tym samym origin. Zablokowane żądania HTTP łącznie: {n}."):
            left, right = template.split("{n}")
            match = re.fullmatch(re.escape(left) + r"([0-9]+)" + re.escape(right), text)
            if match:
                return self("blocked", n=match.group(1))
        return text
