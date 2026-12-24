# yaSEO Technical SEO guide

## Inputs and checks

Use start and pages with absolute URL and observed status per node. Set target=true only for pages intended for search. blocked reflects an actual matched robots rule for the chosen bot. robots contains only applicable directives from headers and markup. Canonical is an array of resolved links. Include optional location, sitemap, title, links, text_chars and rendered. A missing field differs from a confirmed empty array. Use complete_links=true only for a complete navigation graph with a links array for every HTTP 200 node. Fragments are removed. Check query variants separately without secrets.

For local saved HTML run `python3 scripts/extract.py --url https://example.com/ --html page.html --out page.json`. Optionally add --rendered dom.html. The output is one page record. Supply observed HTTP status, directives from headers and crawl context separately. The extractor reads local HTML and never makes network calls. Counted text is a diagnostic proxy. Verify suspicious values in the browser.

A missing canonical alone is not an error. Intentional 404s can be appropriate. Keep sitemap membership, crawlability, indexability and actual indexing separate. For localized alternatives hand the same page records to the international workflow.

## Running the bundled tool

Use Python 3.10+ without additional packages. Resolve S to the absolute skill directory. Keep all generated data outside the skill. In PowerShell, use `py -3 "$S\scripts\audit.py" input.json --lang en --out audit-01`. On Linux and macOS, use `python3 "$S/scripts/audit.py" input.json --lang pl --out audit-01`. Adapt the language tag to the request.

- The script accepts UTF-8 JSON up to 64 MiB. For CSV or TSV, map actual header names explicitly to the documented fields with the standard library. Check delimiter, date format, percentages and decimal separator before converting. Avoid formula execution. Preserve missing values. If an input is unsupported, explain the missing fields and still examine the available evidence.
- Omit --out for an initial console review. Inspect report.json for all records and signals. HTML and Markdown show up to 100 findings, ordered by triage level. The examples are fictitious and use reserved domains.
- To customize a file, run the same command with `--lang fr --template draft.json` instead of --out. Replace fr with the chosen language. Keep lang, field names, message IDs and the order of the ui array. Translate all ui and messages values yourself into the target language. English and Polish are built in. Write decision and a short next_steps list in that language, based on the actual results. Keep evidence and machine identifiers unchanged. Do this automatically without external translation.
- Run again on the same input with `--lang fr --brief draft.json --out audit-02`. Verify language, decision, sample size, evidence and links. Reports are written to a new folder as report.md, report.html and report.json. Never overwrite an existing report.
- Run offline tests with `python3 -B -m unittest discover -s "$S/scripts" -p "test_*.py"` or use the equivalent Windows launcher.

## Primary references

- [Canonical signals](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls)
- [Blocking indexing](https://developers.google.com/search/docs/crawling-indexing/block-indexing)
- [Robots directives](https://developers.google.com/search/docs/crawling-indexing/robots-meta-tag)
- [JavaScript SEO](https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics)
