# Search Console demo

[English guide](../INSTALL.md) · [Polski](#polski) · [Source data](../../skills/yaseo-gsc/references/example.json)

## English

The site and queries in this example are fictional. The script compares mobile web searches in Poland over two consecutive 28-day periods. For “boots”, impressions fell from 1,000 to 900 and CTR from 10% to 5%. At the original CTR that means 10 fewer clicks from lower visibility. Of the 55 lost clicks, the remaining 45 reflect the lower CTR. The second query appears in just one period. Treat the other period as unknown.

Run this from the source repository with Python 3.10+. On Windows replace `python3` with `py -3`. Use a fresh output directory for each run.

```sh
python3 -B skills/yaseo-gsc/scripts/audit.py skills/yaseo-gsc/references/example.json --lang en --brief docs/demo/brief-en.json --out reports/demo-en
```

Open `reports/demo-en/report.html`. The script computes the numbers and flags the missing comparison. The [example brief](brief-en.json) supplies the analyst's summary and next step. Omit `--brief docs/demo/brief-en.json` for a raw audit. Only use this brief with these synthetic data.

![English HTML output](../assets/gsc-en.png)

## Polski

Strona i dane w przykładzie są fikcyjne. Skrypt porównuje dwa kolejne okresy po 28 dni dla wyszukiwań mobilnych w Polsce. Fraza „boots” miała najpierw 1000 wyświetleń, potem 900. Przy początkowym CTR 10% oznaczałoby to spadek o 10 kliknięć. Pozostałe 45 z utraconych 55 kliknięć wiąże się ze zmianą CTR na 5%. Dla drugiej frazy brakuje jednego okresu. Nie da się więc określić zmiany.

W głównym katalogu repozytorium uruchom polecenie w PowerShellu. Na macOS lub Linuksie zamień `py -3` na `python3`. Użyj Pythona 3.10+ i za każdym razem podaj nową nazwę folderu wynikowego.

```powershell
py -3 -B skills/yaseo-gsc/scripts/audit.py skills/yaseo-gsc/references/example.json --lang pl --brief docs/demo/brief-pl.json --out reports/demo-pl
```

Otwórz `reports/demo-pl/report.html`. Skrypt oblicza wartości i wykrywa brak danych. [Przykładowy komentarz](brief-pl.json) dostarcza podsumowanie i sugestię kolejnego kroku. Jeśli chcesz zobaczyć same wyniki, pomiń `--brief docs/demo/brief-pl.json`. Ten komentarz dotyczy tylko danych z przykładu.

![Polski raport HTML](../assets/gsc-pl.png)

[Polska instrukcja instalacji](../INSTALL.pl.md)
