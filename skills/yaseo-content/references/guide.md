# yaSEO Content Audit guide

## Inputs and checks

Use inclusive before and after windows. For each page supply the canonical URL, its human-verified intent, page-level GSC before_clicks and after_clicks, and optional published date, essential, seasonal, outdated, key_events and referring_domains. Use verified booleans. Mark unknown counts by omission. Query arrays use one normalized query and impressions in the same recent scope per page. Query totals may omit data. Never reconstruct page clicks from them.

The script flags a 20% or larger decline with at least min_clicks previous clicks (default 20). Weighted query overlap is the sum of smaller impression counts divided by the sum of larger counts across the union of queries. It is sensitive to traffic scale. Default review threshold 0.50. Override overlap with a fraction from 0.01 to 1. These review heuristics are not search engine rules. Common terms with over 100 pages are skipped for candidate generation. Split very large inventories by intent. The protected flag only reflects positive supplied evidence. False never grants permission to delete.

## Running the bundled tool

Use Python 3.10+ without additional packages. Resolve S to the absolute skill directory. Keep all generated data outside the skill. In PowerShell, use `py -3 "$S\scripts\audit.py" input.json --lang en --out audit-01`. On Linux and macOS, use `python3 "$S/scripts/audit.py" input.json --lang pl --out audit-01`. Adapt the language tag to the request.

- The script accepts UTF-8 JSON up to 64 MiB. For CSV or TSV, map actual header names explicitly to the documented fields with the standard library. Check delimiter, date format, percentages and decimal separator before converting. Avoid formula execution. Preserve missing values. If an input is unsupported, explain the missing fields and still examine the available evidence.
- Omit --out for an initial console review. Inspect report.json for all records and signals. HTML and Markdown show up to 100 findings, ordered by triage level. The examples are fictitious and use reserved domains.
- To customize a file, run the same command with `--lang fr --template draft.json` instead of --out. Replace fr with the chosen language. Keep lang, field names, message IDs and the order of the ui array. Translate all ui and messages values yourself into the target language. English and Polish are built in. Write decision and a short next_steps list in that language, based on the actual results. Keep evidence and machine identifiers unchanged. Do this automatically without external translation.
- Run again on the same input with `--lang fr --brief draft.json --out audit-02`. Verify language, decision, sample size, evidence and links. Reports are written to a new folder as report.md, report.html and report.json. Never overwrite an existing report.
- Run offline tests with `python3 -B -m unittest discover -s "$S/scripts" -p "test_*.py"` or use the equivalent Windows launcher.

## Primary references

- [Useful content](https://developers.google.com/search/docs/fundamentals/creating-helpful-content)
- [Traffic drops](https://developers.google.com/search/docs/monitor-debug/debugging-search-traffic-drops)
- [Redirects](https://developers.google.com/search/docs/crawling-indexing/301-redirects)
