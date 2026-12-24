# Instalacja yaSEO Skills

[Wróć do listy skilli](../README.pl.md) · [English](INSTALL.md) · [Wydanie v1.0.0](https://github.com/hsr88/yaseo-skills/releases/tag/v1.0.0)

**Który folder otworzyć?** W Codexie otwórz folder strony, którą chcesz sprawdzić. Do testów możesz użyć nowego, pustego projektu. Instalacja lokalna umieści skille w podfolderze `.agents/skills/` i nie zmieni innych projektów.

**Dostęp do prywatnego repozytorium.** Dopóki repo jest prywatne, użyj konta GitHub, które może otworzyć [stronę projektu](https://github.com/hsr88/yaseo-skills). Przeglądarka i terminal mogą korzystać z różnych kont. Jeśli dostęp działa tylko w przeglądarce, wybierz [instalację ręczną](#instalacja-ręczna). Nie wklejaj tokenów do czatu ani do komend.

## Zacznij w Codexie

1. Otwórz projekt w Codexie i rozpocznij rozmowę.
2. Wklej wiadomość z [pierwszej opcji w README](../README.pl.md#instalacja-w-projekcie). Przed zatwierdzeniem zmian sprawdź, w którym projekcie pracuje agent.
3. Po instalacji otwórz nową rozmowę w tym projekcie. Wpisz `$yaseo`, żeby zobaczyć podpowiedzi. W terminalowej wersji Codexa lub we wtyczce do edytora możesz też użyć `/skills`.
4. Wybierz `yaseo-gsc` i wykonaj [próbny audyt](#sprawdź-instalację).

## Przygotuj terminal

- **Windows** · Otwórz folder projektu w Eksploratorze plików. Kliknij prawym przyciskiem myszy puste miejsce i wybierz **Otwórz w terminalu**. Użyj PowerShella.
- **macOS lub Linux** · Otwórz terminal w katalogu projektu. Komenda `pwd` pokaże bieżącą ścieżkę.
- **Wymagania** · Zainstaluj [Node.js](https://nodejs.org/en/download) 22.20+ z npm, [Git](https://git-scm.com/downloads) oraz [Pythona](https://www.python.org/downloads/) 3.10+ do analizy danych. Po instalacji ponownie otwórz terminal.

Sprawdź wersje narzędzi. Wersję Pythona sprawdzisz przez `py -3 --version` na Windowsie albo `python3 --version` na macOS i Linuksie.

```sh
node --version
npm --version
git --version
```

Gdy nie udaje się pobrać prywatnego repozytorium, wpisz `git ls-remote https://github.com/hsr88/yaseo-skills.git HEAD`. Jeśli zobaczysz identyfikator commitu, Git ma dostęp do repozytorium. Jeśli masz [GitHub CLI](https://cli.github.com/), sprawdź konto przez `gh auth status` i w razie potrzeby zaloguj się przez `gh auth login --web`. Użyj tego samego środowiska, w którym pracuje Codex.

## Opcje instalacji

Wybierz jedną komendę. Przy pierwszym użyciu `npx` może zapytać o pobranie [instalatora skills](https://github.com/vercel-labs/skills). Pomiń `--yes`, jeśli chcesz zatwierdzić wybór samodzielnie. Przed ponowną instalacją zrób kopię własnych zmian w folderach yaSEO.

**Cała dziesiątka w tym projekcie** · Pobiera bieżącą wersję z domyślnej gałęzi.

```sh
npx skills add hsr88/yaseo-skills --agent codex --skill "*" --yes
```

**Tylko Search Console** · Zamiast `yaseo-gsc` możesz wpisać inną [nazwę skilla](../README.pl.md#wybierz-skill).

```sh
npx skills add hsr88/yaseo-skills --agent codex --skill yaseo-gsc --yes
```

**Konkretne wydanie** · Pobiera wersję 1.0.0, nawet jeśli w domyślnej gałęzi są już nowsze zmiany.

```sh
npx skills add hsr88/yaseo-skills@v1.0.0 --agent codex --skill "*" --yes
```

**Wszystkie projekty na Twoim koncie użytkownika** · To instalacja globalna. Wybierz ją, jeśli chcesz używać tych samych skilli w wielu projektach.

```sh
npx skills add hsr88/yaseo-skills --agent codex --skill "*" --global --yes
```

**Podgląd listy bez instalowania**

```sh
npx skills add hsr88/yaseo-skills --list
```

## Instalacja ręczna

Wystarczy pobrać pliki przez przeglądarkę. Przy tej metodzie możesz pominąć Node.js i Git. Do skryptów analitycznych nadal potrzebujesz Pythona 3.10 lub nowszego.

1. Wejdź w [Releases](https://github.com/hsr88/yaseo-skills/releases/tag/v1.0.0). W sekcji **Assets** pobierz **yaseo-skills-v1.0.0.zip**. Plik `SHA256SUMS.txt` zawiera sumę kontrolną archiwum.
2. Rozpakuj ZIP do pustego katalogu. Zobaczysz 10 folderów zaczynających się od `yaseo-`. Jeśli wybierzesz automatyczne archiwum GitHuba **Source code (zip)**, po rozpakowaniu znajdziesz te foldery wewnątrz `skills/`.
3. W folderze projektu utwórz katalog `.agents`, a w nim `skills`, jeśli jeszcze ich nie masz. Na macOS ukryte katalogi pokażesz przez **Command + Shift + .**, a w menedżerach plików na Linuksie przez **Ctrl + H**.
4. Do `.agents/skills/` skopiuj wszystkie 10 folderów lub tylko wybrany. Zachowaj całą zawartość każdego skilla, w tym `LICENSE`, `references` i `scripts`. Zostaw pozostałe skille w projekcie.
5. Dla Search Console sprawdź ścieżkę `.agents/skills/yaseo-gsc/SKILL.md`. Uważaj, by nie powstał dodatkowy poziom `skills/`. Otwórz ponownie Codexa w tym projekcie.

## Sprawdź instalację

Wklej do Codexa tę wiadomość.

```text
$yaseo-gsc Skorzystaj tylko z przykładu references/example.json
w katalogu skilla. Bez połączenia z Google porównaj kliknięcia dla „boots”,
wyjaśnij zmianę CTR i powiedz, czego nie wiemy o frazie „winter boots”.
```

Oczekuj **spadku kliknięć ze 100 do 45**, zmiany **CTR z 10% do 5%** oraz informacji, że drugiej frazy nie da się porównać. Na spadek składa się 10 kliknięć związanych z wyświetleniami i 45 związanych z CTR. Same liczby nie przesądzają o przyczynie. [Zobacz przykładowy raport](demo/README.md#polski).

## Rozwiązywanie problemów

| Problem | Co sprawdzić |
| --- | --- |
| Brak `npx` lub PowerShell blokuje `npx.ps1` | Sprawdź Node.js i npm. Na Windowsie spróbuj `npx.cmd` zamiast `npx`. |
| GitHub zwraca 404 lub błąd logowania | Sprawdź dostęp w przeglądarce i terminalu. Gdy działa tylko przeglądarka, wybierz instalację z ZIP-a. |
| Codex nie widzi skilla | Sprawdź, czy otwarto właściwy projekt i czy w kompletnym folderze skilla jest `SKILL.md`. W razie potrzeby uruchom Codexa ponownie. |
| Skill pojawia się dwa razy | Sprawdź, czy masz kopię lokalną i globalną. Przed usunięciem duplikatu zachowaj własne zmiany. |
| Brakuje danych GSC lub GA4 | Podłącz odpowiednią usługę osobno albo użyj eksportu. Przykład działa offline. |
| Katalog raportu już istnieje | Wybierz nowy folder wynikowy, żeby zachować poprzedni raport. |

## Kolejne zadania

- `$yaseo-cwv Porównaj dwa załączone pliki Lighthouse. Wskaż różnice w warunkach pomiaru.`
- `$yaseo-content Znajdź w moim spisie stron dwa konkurujące artykuły i sprawdź, czy odpowiadają na to samo pytanie.`
- `$yaseo-technical Sprawdź adresy kanoniczne i dyrektywy dla robotów w projekcie. Przygotuj raport bez zmieniania plików.`

## Dla osób rozwijających projekt

W katalogu źródłowym repozytorium uruchom `python3 -B tools/check.py` lub `py -3 -B tools/check.py` na Windowsie. Skrypt sprawdza licencje, uruchamia testy w Pythonie i Node.js oraz generuje 20 tymczasowych zestawów raportów. Dodaj `--installed "ścieżka/do/projektu/.agents/skills"`, żeby porównać obecną instalację ze źródłami. [Testy automatyczne](../.github/workflows/checks.yml) sprawdzają też instalację i [budowanie ZIP-a](../tools/build_release.py).

[Dokumentacja Codexa](https://developers.openai.com/codex/skills/) · [Instalator skills](https://github.com/vercel-labs/skills) · [Licencja](../LICENSE)
