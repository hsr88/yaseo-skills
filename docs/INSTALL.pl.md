# Instalacja yaSEO Skills

[Wróć do listy skilli](../README.pl.md) · [English](INSTALL.md) · [Wydanie v1.0.0](https://github.com/hsr88/yaseo-skills/releases/tag/v1.0.0)

Wybierz [Codex, Claude Code lub Cursor](#instalacja-w-projekcie) albo [Claude.ai w przeglądarce](#claudeai). Pierwszy audyt działa na dołączonym przykładzie. Do własnych danych potrzebujesz połączenia z odpowiednią usługą w wybranej aplikacji lub eksportu danych.

**Dostęp do repozytorium** · Dopóki jest prywatne, pobieranie wymaga konta GitHub, które może otworzyć [projekt](https://github.com/hsr88/yaseo-skills). Jeśli dostęp działa tylko w przeglądarce, skorzystaj z [instalacji ręcznej](#instalacja-ręczna). Nie wklejaj tokenów do czatu ani poleceń.

## Instalacja w projekcie

Otwórz folder swojej strony w wybranej aplikacji. Do testów wystarczy pusty projekt. Domyślna instalacja dotyczy tylko otwartego projektu. Wybierz [gotową wiadomość dla agenta](#instalacja-przez-agenta), [komendę](#opcje-instalacji) lub [pełny ZIP](#instalacja-ręczna).

| Aplikacja | Katalog w projekcie | Jak uruchomić przykładowy audyt |
| --- | --- | --- |
| Codex | `.agents/skills/` | Wpisz `$yaseo` i wybierz `yaseo-gsc`. |
| Claude Code | `.claude/skills/` | Wpisz `/yaseo-gsc`, spację i treść zadania. |
| Cursor | `.agents/skills/` | W czacie agenta wpisz `/` i wyszukaj `yaseo-gsc`. |

Codex i Cursor czytają ten sam katalog. Jeśli masz już w nim yaSEO, zacznij od nowej rozmowy i sprawdź dostępność skilli. Przy instalacji w trzech aplikacjach instalator może utworzyć w `.claude/skills/` odnośniki do wspólnych plików. Zachowaj oba katalogi.

## Instalacja przez agenta

Otwórz wybrany projekt i wklej poniższą prośbę do Codexa, Claude Code lub Cursora. Sprawdź katalog roboczy przed zatwierdzeniem polecenia.

```text
Zainstaluj 10 skilli z https://github.com/hsr88/yaseo-skills
tylko w tym projekcie. Sprawdź Git, Node.js, npm i Pythona.
Wybierz z README komendę dla bieżącej aplikacji. Jeśli nie wiesz,
czy używam Codexa, Claude Code czy Cursora, zapytaj mnie.
Zachowaj inne skille. Zatrzymaj się przed nadpisaniem lokalnych zmian.
Sprawdź, czy wszystkie 10 folderów yaSEO zawiera SKILL.md i LICENSE.
Jeśli brakuje dostępu do GitHuba, wskaż, gdzie się zalogować.
Nie proś o wklejanie tokenów do czatu.
```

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

Gdy nie udaje się pobrać prywatnego repozytorium, wpisz `git ls-remote https://github.com/hsr88/yaseo-skills.git HEAD`. Jeśli zobaczysz identyfikator commitu, Git ma dostęp do repozytorium. Jeśli masz [GitHub CLI](https://cli.github.com/), sprawdź konto przez `gh auth status` i w razie potrzeby zaloguj się przez `gh auth login --web`. Użyj tego samego środowiska, w którym pracuje agent.

## Opcje instalacji

Wybierz jedną komendę. Przy pierwszym użyciu `npx` może zapytać o pobranie [instalatora skills](https://github.com/vercel-labs/skills). Pomiń `--yes`, jeśli chcesz zatwierdzić wybór samodzielnie. Przed ponowną instalacją zrób kopię własnych zmian w folderach yaSEO.

**Codex**

```sh
npx skills add hsr88/yaseo-skills --agent codex --skill "*" --yes
```

**Claude Code**

```sh
npx skills add hsr88/yaseo-skills --agent claude-code --skill "*" --yes
```

**Cursor**

```sh
npx skills add hsr88/yaseo-skills --agent cursor --skill "*" --yes
```

**Wszystkie trzy w jednym projekcie**

```sh
npx skills add hsr88/yaseo-skills --agent codex claude-code cursor --skill "*" --yes
```

Poniżej znajdziesz dodatkowe opcje. W każdym przykładzie po `--agent` możesz podać `codex`, `claude-code` lub `cursor`.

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

Z tej opcji możesz skorzystać bez Gita i Node.js. Do uruchomienia skryptów audytowych lokalnie potrzebujesz Pythona 3.10+.

1. Pobierz [yaseo-skills-v1.0.0.zip](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/yaseo-skills-v1.0.0.zip). [SHA256SUMS.txt](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/SHA256SUMS.txt) zawiera sumę kontrolną tej paczki.
2. Rozpakuj archiwum. Zobaczysz 10 folderów `yaseo-*`. W automatycznym archiwum GitHuba **Source code (zip)** te same foldery znajdziesz wewnątrz `skills/`.
3. Utwórz w projekcie `.agents/skills/` dla Codexa i Cursora lub `.claude/skills/` dla Claude Code. Na macOS ukryte katalogi pokażesz skrótem **Command + Shift + .**, a w wielu menedżerach plików Linuksa skrótem **Ctrl + H**.
4. Skopiuj wybrane foldery w całości, razem z `LICENSE`, `scripts` i `references`. Zachowaj pozostałe skille. Sprawdź np. `.agents/skills/yaseo-gsc/SKILL.md` lub `.claude/skills/yaseo-gsc/SKILL.md`. Otwórz nową rozmowę w tym projekcie.

## Claude.ai

Ta metoda działa w przeglądarce bez terminala. Archiwum zawiera jeden folder skilla. Każdy skill wgrywasz osobno. Plików z prywatnego projektu używaj tylko na koncie, na które możesz je przesłać.

1. W **Settings → Capabilities** włącz **Create and edit files** lub **Code execution and file creation**, zależnie od wersji interfejsu. Na koncie firmowym dostęp do skilli i wykonywania kodu może wymagać zgody administratora.
2. Otwórz [listę 10 skilli](../README.pl.md#wybierz-skill) i kliknij **Pobierz ZIP** przy wybranym wierszu. Do przykładu użyj [yaseo-gsc.zip](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/yaseo-gsc.zip). Pozostaw plik spakowany.
3. Otwórz [Plugins](https://claude.ai/plugins) i wybierz **Add → Upload plugin**. Jeśli widzisz **Customize**, przejdź do **Customize → Skills → + → Create skill → Upload a skill**.
4. Wskaż pojedyncze archiwum. W **Your plugins** lub **Skills** sprawdź, czy skill jest włączony. Rozpocznij nową rozmowę i wklej prośbę z następnej sekcji. Powtórz import dla kolejnych skilli.

Przy błędzie importu sprawdź, czy ZIP ma na pierwszym poziomie tylko jeden katalog, np. `yaseo-gsc/SKILL.md`. Zbiorcza paczka zawiera dziesięć folderów i służy do instalacji w projekcie. [Sumy kontrolne 10 paczek](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/SHA256SUMS-claude-ai.txt) · [Pomoc Claude.ai](https://support.claude.com/en/articles/12512180-use-skills-in-claude)

## Sprawdź instalację

Wybierz skill zgodnie z [tabelą aplikacji](#instalacja-w-projekcie). W Claude.ai wystarczy wysłać poniższą prośbę.

```text
Użyj yaseo-gsc. Skorzystaj tylko z dołączonego pliku references/example.json.
Bez połączenia z Google porównaj kliknięcia dla „boots”, wyjaśnij zmianę CTR
i powiedz, czego nie wiemy o frazie „winter boots”.
```

Oczekuj **spadku kliknięć ze 100 do 45**, zmiany **CTR z 10% do 5%** oraz informacji, że drugiej frazy nie da się porównać. Na spadek składa się 10 kliknięć związanych z wyświetleniami i 45 związanych z CTR. Same liczby nie przesądzają o przyczynie. [Zobacz przykładowy raport](demo/README.md#polski).

## Rozwiązywanie problemów

| Problem | Co sprawdzić |
| --- | --- |
| Brak `npx` lub PowerShell blokuje `npx.ps1` | Sprawdź Node.js i npm. Na Windowsie spróbuj `npx.cmd` zamiast `npx`. |
| GitHub zwraca 404 lub błąd logowania | Sprawdź dostęp w przeglądarce i terminalu. Gdy działa tylko przeglądarka, wybierz instalację z ZIP-a. |
| Aplikacja nie widzi skilla | Porównaj ścieżkę z tabelą, sprawdź plik `SKILL.md` i ponownie otwórz projekt. W Claude.ai sprawdź, czy skill jest włączony. |
| Skill pojawia się dwa razy | Sprawdź, czy masz kopię lokalną i globalną. Przed usunięciem duplikatu zachowaj własne zmiany. |
| Brakuje danych GSC lub GA4 | Podłącz odpowiednią usługę osobno albo użyj eksportu. Przykład działa offline. |
| Katalog raportu już istnieje | Wybierz nowy folder wynikowy, żeby zachować poprzedni raport. |

## Kolejne zadania

- `Użyj yaseo-cwv. Porównaj dwa załączone pliki Lighthouse. Wskaż różnice w warunkach pomiaru.`
- `Użyj yaseo-content. Znajdź w moim spisie stron dwa konkurujące artykuły i sprawdź, czy odpowiadają na to samo pytanie.`
- `Użyj yaseo-technical. Sprawdź adresy kanoniczne i dyrektywy dla robotów w projekcie. Przygotuj raport bez zmieniania plików.`

## Dla osób rozwijających projekt

W katalogu źródłowym repozytorium uruchom poniższe polecenia. Na Windowsie zastąp `python3` przez `py -3`.

```sh
python3 -B tools/check.py
python3 -B tools/test_install.py
python3 -B tools/build_release.py v1.0.0 --out dist
```

Pierwszy skrypt testuje licencje, kod i raporty. Drugi instaluje skille w pustych projektach oraz rozpakowuje każdy ZIP i generuje raporty po polsku i angielsku. Trzeci wymaga wolnych nazw plików w `dist/`. Tworzy komplet dla projektów, 10 ZIP-ów do Claude.ai i dwie listy sum kontrolnych. [Testy automatyczne](../.github/workflows/checks.yml) działają na Windowsie i Linuksie. Nie wymagają kont użytkowników i nie wysyłają paczek do Claude.ai.

[Codex](https://developers.openai.com/codex/skills/) · [Claude Code](https://code.claude.com/docs/en/skills) · [Cursor](https://www.skills.sh/agent/cursor) · [Skills CLI](https://github.com/vercel-labs/skills) · [Licencja](../LICENSE)
