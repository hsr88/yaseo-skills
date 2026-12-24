# yaSEO Skills

**10 darmowych skilli SEO do Codexa** · [English](README.md) · [yaSEO](https://yaseo.app/) · [Instalator](https://github.com/vercel-labs/skills) · [Bezpłatne korzystanie i dostęp do źródeł](LICENSE)

Sprawdź, skąd wziął się spadek kliknięć, co spowalnia szablon i które artykuły warto połączyć. Każdy skill ma własne instrukcje, skrypty w Pythonie, dokumentację i testy. Możesz zainstalować cały zestaw albo wybrać jeden skill.

## Instalacja w projekcie

Otwórz terminal w katalogu projektu. Do instalacji przygotuj Node.js 22.20 lub nowszy, npm oraz Git. Skrypty analityczne wymagają Pythona 3.10 lub nowszego. Polecenie jest takie samo w PowerShellu, Bashu i zsh.

```sh
npx skills add hsr88/yaseo-skills --agent codex --skill "*" --yes
```

Polecenie instaluje skille dla Codexa w bieżącym projekcie. Dodaj `-g`, jeśli chcesz z nich korzystać we wszystkich projektach swojego użytkownika. Pomiń `--yes`, żeby przejrzeć wybór przed instalacją. Jeśli PowerShell blokuje uruchamianie skryptów npm, wpisz `npx.cmd` zamiast `npx`.

<details>
<summary>Podgląd listy, pojedynczy skill i instalacja z dysku</summary>

Wyświetl listę bez instalowania.

```sh
npx skills add hsr88/yaseo-skills --list
```

Zainstaluj tylko Search Console.

```sh
npx skills add hsr88/yaseo-skills --agent codex --skill yaseo-gsc --yes
```

Jeśli katalog projektu i rozpakowany folder `yaseo-skills` leżą obok siebie, możesz skorzystać z lokalnej kopii. W razie potrzeby dostosuj ścieżkę.

```sh
npx skills add ../yaseo-skills --agent codex --skill "*" --yes
```

</details>

## Pierwsze polecenie w Codexie

Wpisz `$` i wybierz skill. Jeśli lista po instalacji pozostaje pusta, uruchom ponownie Codexa w docelowym projekcie. Instrukcje zapisano po angielsku. Codex odpowiada w języku Twojej wiadomości. Gdy nie może rozpoznać języka, używa angielskiego.

> $yaseo-gsc Porównaj dwa ostatnie pełne okresy po 28 dni. Które strony straciły najwięcej kliknięć? Oddziel wpływ wyświetleń od CTR i wskaż trzy rzeczy do sprawdzenia.

> $yaseo-cwv Porównaj dwa załączone raporty Lighthouse. Czy mobilny LCP się poprawił? Wskaż różnice w warunkach testu, które utrudniają porównanie.

> $yaseo-content Znajdź artykuły, które odpowiadają na to samo pytanie. Uzasadnij każdą propozycję połączenia i wskaż strony, które warto zostawić osobno.

## Wybierz skill

| Skill | Przykładowe pytanie |
| --- | --- |
| [`yaseo-gsc`](skills/yaseo-gsc/SKILL.md) | Które frazy i strony odpowiadają za spadek kliknięć? |
| [`yaseo-analytics`](skills/yaseo-analytics/SKILL.md) | Czy spadła liczba sesji lub kluczowych zdarzeń w GA4? Co sprawdzić w konfiguracji pomiaru? |
| [`yaseo-technical`](skills/yaseo-technical/SKILL.md) | Czy dyrektywy dla robotów, adresy kanoniczne i wynik renderowania strony są spójne? |
| [`yaseo-cwv`](skills/yaseo-cwv/SKILL.md) | Co o LCP, INP i CLS mówią pomiary użytkowników i testy laboratoryjne? |
| [`yaseo-content`](skills/yaseo-content/SKILL.md) | Które strony odświeżyć, połączyć lub pozostawić bez zmian? |
| [`yaseo-aeo-geo`](skills/yaseo-aeo-geo/SKILL.md) | W których zebranych odpowiedziach AI pojawia się nazwa marki, a w których link do strony? |
| [`yaseo-gap`](skills/yaseo-gap/SKILL.md) | Które tematy porusza konkurencja, a przydałyby się moim czytelnikom? |
| [`yaseo-programmatic`](skills/yaseo-programmatic/SKILL.md) | Jakie błędy szablonu i danych usunąć przed utworzeniem wielu podstron? |
| [`yaseo-local`](skills/yaseo-local/SKILL.md) | Gdzie różnią się adresy, godziny otwarcia lub telefony oddziałów? |
| [`yaseo-international`](skills/yaseo-international/SKILL.md) | Czy hreflang i adresy kanoniczne prawidłowo łączą wersje językowe? |

## Wypróbuj bez konta Google

W głównym katalogu pobranego repozytorium uruchom audyt na [fikcyjnych danych Search Console](skills/yaseo-gsc/references/example.json). Za każdym razem wybierz nowy folder wynikowy.

**Windows PowerShell**

```powershell
py -3 skills/yaseo-gsc/scripts/audit.py skills/yaseo-gsc/references/example.json --lang pl --out reports/demo-pl
```

**macOS lub Linux**

```sh
python3 skills/yaseo-gsc/scripts/audit.py skills/yaseo-gsc/references/example.json --lang pl --out reports/demo-pl
```

Otwórz `reports/demo-pl/report.html`. W tym samym katalogu znajdziesz Markdown i JSON. W przykładzie fraza **boots** straciła 55 kliknięć, ze 100 do 45. Przy poprzednim CTR spadek wyświetleń tłumaczyłby 10 z nich. Pozostałe 45 wiąże się z niższym CTR. Przed wskazaniem przyczyny warto sprawdzić, jak zmieniły się wyniki wyszukiwania i wygląd opisu strony.

## Dostęp do danych

- Instalacja nie przyznaje dostępu do kont Google. Codex może użyć istniejącego, autoryzowanego połączenia lub danych z eksportu. Sprawdź usługę, daty i filtry. Trzymaj dane klientów, klucze i raporty poza repozytorium.
- Instrukcje dla [Search Console](skills/yaseo-gsc/references/guide.md) i [GA4](skills/yaseo-analytics/references/guide.md) opisują format danych i opcjonalne skrypty do odczytu. Do analizy offline wystarcza standardowa biblioteka Pythona.
- [Instrukcja Core Web Vitals](skills/yaseo-cwv/references/data.md) opisuje pliki lokalne, usługi Google i opcjonalny test lokalnej wersji strony przez Playwright i Chromium. Do zewnętrznych usług wysyłaj tylko zatwierdzone publiczne adresy.
- Audyty zapisują raporty HTML, Markdown i JSON. Skrypty mają wbudowaną obsługę angielskiego i polskiego. Dla innych języków agent korzysta z szablonów tłumaczeń opisanych w dokumentacji.

## Sprawdź cały zestaw

W głównym katalogu repozytorium uruchom `py -3 tools/check.py` w Windows albo `python3 tools/check.py` w macOS lub Linuksie. Skrypt sprawdza 11 kopii licencji, uruchamia testy Pythona i Node.js oraz generuje polskie i angielskie raporty dla wszystkich skilli w katalogu tymczasowym. Działa offline. Dodaj `--installed "ścieżka/do/projektu/.agents/skills"`, aby porównać pliki po instalacji z zawartością tego repozytorium.

## Licencja

[yaSEO Community License 1.0](LICENSE) · Copyright © 2026 Krystian Welcel · [yaSEO.app](https://yaseo.app/)

| Co chcesz zrobić | Warunki |
| --- | --- |
| Używać skilli i modyfikować je dla siebie, firmy lub agencji | Bezpłatnie |
| Wystawić klientowi fakturę za audyt, konsultację, wdrożenie lub raport pod własną marką | Dozwolone. W zwykłym raporcie nie musisz umieszczać informacji o yaSEO. |
| Udostępnić skill lub opublikować fork za darmo | Dołącz pełną licencję do każdego skilla, zachowaj informacje o autorze i źródle oraz opisz zmiany. |
| Sprzedawać kopie, dołączać je do płatnego pakietu lub pobierać opłatę za dostęp do skilli | Wymagana jest uprzednia pisemna zgoda. Dotyczy to również wersji po zmianie nazwy lub modyfikacjach, które zachowują istotne chronione fragmenty. |

Możesz podpisać własne zmiany. Zachowaj informację o autorze oryginału i nie sugeruj oficjalnej współpracy z yaSEO. Obowiązuje [pełny angielski tekst licencji](LICENSE). Każdy skill zawiera własną kopię.
