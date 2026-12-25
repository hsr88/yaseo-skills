![yaSEO Skills · 10 darmowych skilli SEO do Codexa, Claude Code, Cursora i Claude.ai](docs/assets/yaseo-skills.webp)

[**English**](README.md) · [Instalacja krok po kroku](docs/INSTALL.pl.md) · [ZIP-y do Claude.ai](#wybierz-skill) · [Wydanie v1.0.0](https://github.com/hsr88/yaseo-skills/releases/tag/v1.0.0) · [Testy](https://github.com/hsr88/yaseo-skills/actions/workflows/checks.yml) · [yaSEO](https://yaseo.app/pl)

# yaSEO · 10 darmowych skilli SEO do Codexa, Claude Code, Cursora i Claude.ai

[![Instalacje skilli w skills.sh](https://skills.sh/b/hsr88/yaseo-skills)](https://skills.sh/hsr88/yaseo-skills)

Skąd się wzięło 55 utraconych kliknięć? Otwórz [przykładowy raport Search Console](docs/demo/README.md#polski) i powtórz analizę na dołączonych danych. Wszystkie skille pobierzesz bez konta yaSEO i bez logowania do GitHuba. Możesz pisać do agenta po polsku.

[Licencja yaSEO](LICENSE) pozwala wykonywać płatne audyty dla klientów. Sprzedaż skilli lub pobieranie opłat za dostęp wymaga pisemnej zgody.

## Instalacja w projekcie

**Korzystasz z Claude.ai w przeglądarce?** Przejdź do [importu ZIP](#import-zip-do-claudeai). Pozostałe aplikacje obsługują instalację w folderze projektu.

Otwórz PowerShell, Bash lub zsh w folderze projektu. Potrzebujesz Gita, Node.js 22.20+ z npm i Pythona 3.10+ do skryptów analitycznych. Wybierz **jedną** komendę. Przed ponowną instalacją zabezpiecz własne zmiany w folderach yaSEO.

### Codex

[Porównaj adres kanoniczny przed wykonaniem JS i po nim](https://yaseo.app/pl/seo-skills-for-codex) · [Dwa przykładowe pliki HTML](docs/demo/codex/README.md)

```sh
npx skills add hsr88/yaseo-skills --agent codex --skill "*" --yes
```

### Claude Code

[Sprawdź parę odnośników hreflang przed scaleniem kodu](https://yaseo.app/pl/seo-skills-for-claude-code).

```sh
npx skills add hsr88/yaseo-skills --agent claude-code --skill "*" --yes
```

### Cursor

[Ustal, dlaczego przeglądarka późno wykrywa zdjęcie produktu](https://yaseo.app/pl/seo-skills-for-cursor).

```sh
npx skills add hsr88/yaseo-skills --agent cursor --skill "*" --yes
```

### Wszystkie trzy aplikacje w jednym projekcie

```sh
npx skills add hsr88/yaseo-skills --agent codex claude-code cursor --skill "*" --yes
```

**Bez terminala** · [Poproś agenta o instalację](docs/INSTALL.pl.md#instalacja-przez-agenta) albo [pobierz komplet](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/yaseo-skills-v1.0.0.zip) i skopiuj rozpakowane foldery `yaseo-*` do `.agents/skills/` dla Codexa i Cursora lub `.claude/skills/` dla Claude Code. [Instrukcja ręczna](docs/INSTALL.pl.md#instalacja-ręczna) · [Jeden skill lub konkretne wydanie](docs/INSTALL.pl.md#opcje-instalacji)

## Import ZIP do Claude.ai

[Wybierz ZIP i wyjaśnij spadek kliknięć w Search Console](https://yaseo.app/pl/seo-skills-for-claude).

1. W [tabeli skilli](#wybierz-skill) kliknij **Pobierz ZIP** przy wybranym skillu. Na początek polecamy [yaseo-gsc.zip](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/yaseo-gsc.zip).
2. W [Claude.ai](https://claude.ai/plugins) wybierz **Plugins → Add → Upload plugin**. Jeśli widzisz starsze menu, wybierz **Customize → Skills → + → Create skill → Upload a skill**.
3. Prześlij pojedynczy ZIP bez rozpakowywania. Włącz skill i powtórz dla kolejnych. [Ustawienia i pomoc przy imporcie](docs/INSTALL.pl.md#claudeai)

## Twój pierwszy audyt

Otwórz nową rozmowę. W Codexie wybierz `$yaseo-gsc`, w Claude Code wpisz `/yaseo-gsc`, a w Cursorze wyszukaj `yaseo-gsc` po wpisaniu `/` w czacie agenta. W Claude.ai wystarczy wysłać poniższą prośbę po włączeniu skilla.

```text
Użyj yaseo-gsc i tylko dołączonego pliku references/example.json.
Pracuj offline. Wyjaśnij zmianę liczby kliknięć dla frazy „boots”.
Oddziel wpływ wyświetleń od CTR, wskaż braki w danych i zaproponuj
jedną rzecz do sprawdzenia.
```

**Oczekiwany wynik** · Liczba kliknięć frazy „boots” spadła ze 100 do 45. Przy poprzednim CTR mniejsza liczba wyświetleń wyjaśnia 10 utraconych kliknięć. Pozostałe 45 wiąże się ze spadkiem CTR z 10% do 5%. Dla frazy „winter boots” mamy dane tylko z jednego okresu.

[![Przykładowy audyt Search Console pokazujący utratę 55 kliknięć i brak danych do porównania](docs/assets/gsc-pl.png)](docs/demo/README.md)

*Zrzut rzeczywistego raportu HTML na fikcyjnych danych z przykładowym komentarzem analityka.* [Odtwórz ten przykład](docs/demo/README.md#polski)

## Wybierz skill

[Porównaj skille, dane wejściowe i raporty](https://yaseo.app/pl/skills).

| Skill | Przykładowe pytanie | Claude.ai |
| --- | --- | --- |
| [`yaseo-gsc`](skills/yaseo-gsc/SKILL.md) | Które frazy i strony odpowiadają za spadek kliknięć? | [Pobierz ZIP](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/yaseo-gsc.zip) |
| [`yaseo-analytics`](skills/yaseo-analytics/SKILL.md) | Czy spadła liczba sesji lub kluczowych zdarzeń w GA4? Co sprawdzić w konfiguracji pomiaru? | [Pobierz ZIP](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/yaseo-analytics.zip) |
| [`yaseo-technical`](skills/yaseo-technical/SKILL.md) | Czy dyrektywy dla robotów, adresy kanoniczne i wynik renderowania strony są spójne? | [Pobierz ZIP](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/yaseo-technical.zip) |
| [`yaseo-cwv`](skills/yaseo-cwv/SKILL.md) | Co o LCP, INP i CLS mówią pomiary użytkowników i testy laboratoryjne? | [Pobierz ZIP](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/yaseo-cwv.zip) |
| [`yaseo-content`](skills/yaseo-content/SKILL.md) | Które strony odświeżyć, połączyć lub pozostawić bez zmian? | [Pobierz ZIP](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/yaseo-content.zip) |
| [`yaseo-aeo-geo`](skills/yaseo-aeo-geo/SKILL.md) | W których zebranych odpowiedziach AI pojawia się nazwa marki, a w których link do strony? | [Pobierz ZIP](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/yaseo-aeo-geo.zip) |
| [`yaseo-gap`](skills/yaseo-gap/SKILL.md) | Które tematy porusza konkurencja, a przydałyby się moim czytelnikom? | [Pobierz ZIP](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/yaseo-gap.zip) |
| [`yaseo-programmatic`](skills/yaseo-programmatic/SKILL.md) | Jakie błędy szablonu i danych usunąć przed utworzeniem wielu podstron? | [Pobierz ZIP](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/yaseo-programmatic.zip) |
| [`yaseo-local`](skills/yaseo-local/SKILL.md) | Gdzie różnią się adresy, godziny otwarcia lub telefony oddziałów? | [Pobierz ZIP](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/yaseo-local.zip) |
| [`yaseo-international`](skills/yaseo-international/SKILL.md) | Czy hreflang i adresy kanoniczne prawidłowo łączą wersje językowe? | [Pobierz ZIP](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/yaseo-international.zip) |

## Jak użyć własnych danych

Skorzystaj z połączeń dostępnych w Twoim środowisku lub przekaż eksporty danych. Sama instalacja nie daje dostępu do kont Google. Przed audytem sprawdź usługę i zakres dat. Zapisuj dane klientów, klucze i raporty poza repozytorium.

- Instrukcje dla [Search Console](skills/yaseo-gsc/references/guide.md) i [Analytics](skills/yaseo-analytics/references/guide.md) opisują format plików i opcjonalne skrypty do odczytu.
- [Core Web Vitals](skills/yaseo-cwv/references/data.md) obsługuje zapisane pomiary i opcjonalne testy strony. Usługom zewnętrznym przekazuj tylko zatwierdzone publiczne adresy.
- Audyty zapisują raporty HTML, Markdown i JSON. Skrypty mają wbudowaną obsługę angielskiego i polskiego. Dla innych języków agent korzysta z szablonów tłumaczeń opisanych w dokumentacji.

[Więcej przykładów, rozwiązywanie problemów i testy lokalne](docs/INSTALL.pl.md) · [Historia wydań](CHANGELOG.md)

## Licencja

[yaSEO Community License 1.0](LICENSE) · Copyright © 2026 Krystian Welcel · [yaSEO.app](https://yaseo.app/pl)

| Co chcesz zrobić | Warunki |
| --- | --- |
| Używać skilli i modyfikować je dla siebie, firmy lub agencji | Bezpłatnie |
| Wystawić klientowi fakturę za audyt, konsultację, wdrożenie lub raport pod własną marką | Dozwolone. W zwykłym raporcie nie musisz umieszczać informacji o yaSEO. |
| Udostępnić skill lub opublikować fork za darmo | Dołącz pełną licencję do każdego skilla, zachowaj informacje o autorze i źródle oraz opisz zmiany. |
| Sprzedawać kopie, dołączać je do płatnego pakietu lub pobierać opłatę za dostęp do skilli | Wymagana jest uprzednia pisemna zgoda. Dotyczy to również wersji po zmianie nazwy lub modyfikacjach, które zachowują istotne chronione fragmenty. |

Możesz podpisać własne zmiany. Zachowaj informację o autorze oryginału i nie sugeruj oficjalnej współpracy z yaSEO. Obowiązuje [pełny angielski tekst licencji](LICENSE). Każdy skill zawiera własną kopię.
