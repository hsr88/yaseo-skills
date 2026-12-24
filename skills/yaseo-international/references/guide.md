# yaSEO International SEO guide

## Inputs and checks

Pass pages grouped by cluster and intended locale. URLs are absolute. Provide observed status, canonical array, robots directives, blocked flag, html_lang and alternates as objects with lang and href. Keep duplicates. Use separate runs per method. Unobserved destinations cannot be assessed. To extract local files use `python3 scripts/extract.py --url https://example.com/ --html source.html --out page.json`. Add --rendered dom.html when available. Supply cluster, intended locale, HTTP evidence and crawl state before analyzing. Do not normalize relative alternate hrefs into valid annotations.

The bundled factual code lists in codes.json cover ISO 639-1, 3166-1 alpha-2 and 15924 script identifiers from the system ISO tables. Recheck new or deprecated codes against current provider documentation. A valid syntax does not confirm the intended market. Treat en-GB, zh-Hant and x-default distinctly. An alias pointing at an existing default URL can be deliberate.

## Running the bundled tool

Use Python 3.10+ without additional packages. Resolve S to the absolute skill directory. Keep all generated data outside the skill. In PowerShell, use `py -3 "$S\scripts\audit.py" input.json --lang en --out audit-01`. On Linux and macOS, use `python3 "$S/scripts/audit.py" input.json --lang pl --out audit-01`. Adapt the language tag to the request.

- The script accepts UTF-8 JSON up to 64 MiB. For CSV or TSV, map actual header names explicitly to the documented fields with the standard library. Check delimiter, date format, percentages and decimal separator before converting. Avoid formula execution. Preserve missing values. If an input is unsupported, explain the missing fields and still examine the available evidence.
- Omit --out for an initial console review. Inspect report.json for all records and signals. HTML and Markdown show up to 100 findings, ordered by triage level. The examples are fictitious and use reserved domains.
- To customize a file, run the same command with `--lang fr --template draft.json` instead of --out. Replace fr with the chosen language. Keep lang, field names, message IDs and the order of the ui array. Translate all ui and messages values yourself into the target language. English and Polish are built in. Write decision and a short next_steps list in that language, based on the actual results. Keep evidence and machine identifiers unchanged. Do this automatically without external translation.
- Run again on the same input with `--lang fr --brief draft.json --out audit-02`. Verify language, decision, sample size, evidence and links. Reports are written to a new folder as report.md, report.html and report.json. Never overwrite an existing report.
- Run offline tests with `python3 -B -m unittest discover -s "$S/scripts" -p "test_*.py"` or use the equivalent Windows launcher.

## Primary references

- [Localized variants](https://developers.google.com/search/docs/specialty/international/localized-versions)
- [Multi-regional sites](https://developers.google.com/search/docs/specialty/international/managing-multi-regional-sites)
- [Canonicalization](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls)
