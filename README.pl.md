![yaSEO Skills · 10 skilli SEO do Codexa](docs/assets/yaseo-skills.webp)

[**English**](README.md) · [Instrukcja instalacji](docs/INSTALL.pl.md) · [Pobierz ZIP](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/yaseo-skills-v1.0.0.zip) · [Co nowego](CHANGELOG.md) · [Testy](https://github.com/hsr88/yaseo-skills/actions/workflows/checks.yml) · [yaSEO](https://yaseo.app/)

# yaSEO Skills

Sprawdź, skąd wziął się spadek kliknięć, które artykuły rywalizują o te same frazy i co spowalnia szablon. **10 darmowych skilli SEO do Codexa** pomaga przeanalizować dane i wybrać kolejne działania. Pisz w swoim języku.

**[Bezpłatne korzystanie i dostęp do źródeł](LICENSE)** · Możesz robić płatne audyty dla klientów. Sprzedaż skilli lub pobieranie opłat za dostęp wymaga pisemnej zgody.

## Instalacja w projekcie

Wybierz **jeden** sposób. Dopóki repozytorium jest prywatne, zaloguj się na konto GitHub z dostępem do niego. Do przykładowego audytu nie potrzebujesz konta Google.

### 1 · Zleć instalację Codexowi

Otwórz projekt swojej strony w Codexie. Skopiuj tę wiadomość do czatu.

```text
Zainstaluj wszystkie 10 skilli z https://github.com/hsr88/yaseo-skills
tylko w tym projekcie. Najpierw sprawdź Git, Node.js, npm i Pythona.
Użyj komendy z README repozytorium. Zachowaj moje pozostałe skille.
Zatrzymaj się przed nadpisaniem lokalnych zmian.
Sprawdź obecność 10 katalogów yaSEO i ich licencji w .agents/skills.
Jeśli brakuje dostępu do GitHuba, wskaż, gdzie się zalogować.
Nie proś o wklejanie tokenów do czatu.
```

### 2 · Wklej komendę do terminala

Otwórz PowerShell, Bash lub zsh w katalogu projektu. Instalator wymaga Gita i Node.js 22.20+ z npm. Do skryptów analitycznych potrzebujesz Pythona 3.10+.

```sh
npx skills add hsr88/yaseo-skills --agent codex --skill "*" --yes
```

[Jak zainstalować jeden skill, wybraną wersję lub cały zestaw we wszystkich projektach](docs/INSTALL.pl.md#opcje-instalacji)

### 3 · Skopiuj pliki ręcznie

[Pobierz ZIP z wersją 1.0.0](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/yaseo-skills-v1.0.0.zip). Rozpakuj go i skopiuj 10 folderów `yaseo-*` do `.agents/skills/` w katalogu projektu. Zachowaj zawartość każdego folderu. [Instrukcja krok po kroku](docs/INSTALL.pl.md#instalacja-ręczna)

## Twój pierwszy audyt

Wpisz `$` w Codexie, wybierz `yaseo-gsc` i wyślij poniższą prośbę. Jeśli skilla nie widać, otwórz ponownie Codexa w tym samym projekcie.

```text
$yaseo-gsc Zrób audyt offline na pliku references/example.json dołączonym
do tego skilla. Wyjaśnij zmianę liczby kliknięć dla frazy „boots”.
Oddziel wpływ wyświetleń od CTR, wskaż braki w danych i zaproponuj
jedną rzecz do sprawdzenia.
```

**Oczekiwany wynik** · Liczba kliknięć frazy „boots” spadła ze 100 do 45. Przy poprzednim CTR mniejsza liczba wyświetleń wyjaśnia 10 utraconych kliknięć. Pozostałe 45 wiąże się ze spadkiem CTR z 10% do 5%. Dla frazy „winter boots” mamy dane tylko z jednego okresu.

[![Przykładowy audyt Search Console pokazujący utratę 55 kliknięć i brak danych do porównania](docs/assets/gsc-pl.png)](docs/demo/README.md)

*Zrzut rzeczywistego raportu HTML na fikcyjnych danych z przykładowym komentarzem analityka.* [Odtwórz ten przykład](docs/demo/README.md#polski)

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

## Jak użyć własnych danych

Skorzystaj z połączeń dostępnych w Twoim środowisku lub przekaż eksporty danych. Sama instalacja nie daje dostępu do kont Google. Przed audytem sprawdź usługę i zakres dat. Zapisuj dane klientów, klucze i raporty poza repozytorium.

- Instrukcje dla [Search Console](skills/yaseo-gsc/references/guide.md) i [Analytics](skills/yaseo-analytics/references/guide.md) opisują format plików i opcjonalne skrypty do odczytu.
- [Core Web Vitals](skills/yaseo-cwv/references/data.md) obsługuje zapisane pomiary i opcjonalne testy strony. Usługom zewnętrznym przekazuj tylko zatwierdzone publiczne adresy.
- Audyty zapisują raporty HTML, Markdown i JSON. Skrypty mają wbudowaną obsługę angielskiego i polskiego. Dla innych języków agent korzysta z szablonów tłumaczeń opisanych w dokumentacji.

[Więcej przykładów, rozwiązywanie problemów i testy lokalne](docs/INSTALL.pl.md) · [Historia wydań](CHANGELOG.md)

## Licencja

[yaSEO Community License 1.0](LICENSE) · Copyright © 2026 Krystian Welcel · [yaSEO.app](https://yaseo.app/)

| Co chcesz zrobić | Warunki |
| --- | --- |
| Używać skilli i modyfikować je dla siebie, firmy lub agencji | Bezpłatnie |
| Wystawić klientowi fakturę za audyt, konsultację, wdrożenie lub raport pod własną marką | Dozwolone. W zwykłym raporcie nie musisz umieszczać informacji o yaSEO. |
| Udostępnić skill lub opublikować fork za darmo | Dołącz pełną licencję do każdego skilla, zachowaj informacje o autorze i źródle oraz opisz zmiany. |
| Sprzedawać kopie, dołączać je do płatnego pakietu lub pobierać opłatę za dostęp do skilli | Wymagana jest uprzednia pisemna zgoda. Dotyczy to również wersji po zmianie nazwy lub modyfikacjach, które zachowują istotne chronione fragmenty. |

Możesz podpisać własne zmiany. Zachowaj informację o autorze oryginału i nie sugeruj oficjalnej współpracy z yaSEO. Obowiązuje [pełny angielski tekst licencji](LICENSE). Każdy skill zawiera własną kopię.
