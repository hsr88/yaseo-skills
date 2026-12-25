# A canonical tag changes after rendering

[Codex guide](https://yaseo.app/seo-skills-for-codex) · [Po polsku](#polski)

The two files are synthetic snapshots of the same product URL, `https://shop.example/mugs/blue`. Read [source.html](source.html) as the initial server response and [rendered.html](rendered.html) as the saved DOM. These files contain no scripts and make no requests. Use the files locally. The example domain is fictional.

Ask Codex to try this in a checkout of this repository.

```text
$yaseo-technical Compare docs/demo/codex/source.html and docs/demo/codex/rendered.html for https://shop.example/mugs/blue. Report the two canonical targets, cite the lines and propose a regression test. Use only these files. Do not fetch the URL or edit anything.
```

Line 6 points at the category in the response and at the product in the DOM. If the product has its own search page, check for one canonical pointing to the clean product URL in both snapshots. The files alone cannot identify the code responsible or Google's chosen URL.

## Polski

[Poradnik do Codexa](https://yaseo.app/pl/seo-skills-for-codex)

To dwa przykładowe zapisy tej samej karty produktu. W repozytorium masz [odpowiedź serwera](source.html) i [DOM po wykonaniu JavaScriptu](rendered.html). Domena jest fikcyjna. Pracuj na lokalnych plikach.

```text
$yaseo-technical Porównaj docs/demo/codex/source.html i docs/demo/codex/rendered.html dla https://shop.example/mugs/blue. Wskaż adresy kanoniczne i numery wierszy. Zaproponuj test regresji. Pracuj tylko na tych plikach, bez zmian w kodzie i zapytań do serwera.
```

W wierszu 6 serwer wskazuje kategorię, a DOM produkt. Jeśli karta produktu ma być osobnym wynikiem wyszukiwania, w obu plikach powinien być jeden canonical prowadzący do czystego adresu produktu. Z tych danych nie da się ustalić przyczyny zmiany w kodzie ani adresu wybranego przez Google.
