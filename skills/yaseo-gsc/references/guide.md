# yaSEO Search Console guide

## Inputs and checks

Use property, before and after inclusive ISO date pairs, dimension, a common scope description and rows. Each row contains period, key, nonnegative clicks and impressions, optionally position. Supply a single grouping dimension per run. Use query, page, device, country or total. For total use key total. The script rejects duplicate keys in one period, unequal lengths and overlapping dates. A missing row stays unknown. Set partial=true on incomplete extracts. Set min_impressions to your review threshold (default 100 in each window). This is an analysis choice.

CTR is a fraction. The CTR delta is in percentage points. The impressions term is (new impressions − old impressions) × old CTR. The CTR term is new impressions × (new CTR − old CTR). The unrounded terms sum to the change in clicks. This accounting identity does not show causation.

Use the existing integration first. If a Google read-only access token is already provisioned as YASEO_GOOGLE_ACCESS_TOKEN and this property is authorized, the optional adapter can retrieve two windows. Run `python3 scripts/google_read.py --property sc-domain:example.com --end 2026-10-26 --days 28 --dimension page --out data.json` with real values. The end date must be a known final date. The adapter requests web search only, unfiltered by country and device, up to 50,000 rows per window. It does not expose a key or change the property. Check totals separately even after pagination. Use a connected tool for filtered requests. Never fetch data for a domain just because it appears in the example.

## Running the bundled tool

Use Python 3.10+ without additional packages. Resolve S to the absolute skill directory. Keep all generated data outside the skill. In PowerShell, use `py -3 "$S\scripts\audit.py" input.json --lang en --out audit-01`. On Linux and macOS, use `python3 "$S/scripts/audit.py" input.json --lang pl --out audit-01`. Adapt the language tag to the request.

- The script accepts UTF-8 JSON up to 64 MiB. For CSV or TSV, map actual header names explicitly to the documented fields with the standard library. Check delimiter, date format, percentages and decimal separator before converting. Avoid formula execution. Preserve missing values. If an input is unsupported, explain the missing fields and still examine the available evidence.
- Omit --out for an initial console review. Inspect report.json for all records and signals. HTML and Markdown show up to 100 findings, ordered by triage level. The examples are fictitious and use reserved domains.
- To customize a file, run the same command with `--lang fr --template draft.json` instead of --out. Replace fr with the chosen language. Keep lang, field names, message IDs and the order of the ui array. Translate all ui and messages values yourself into the target language. English and Polish are built in. Write decision and a short next_steps list in that language, based on the actual results. Keep evidence and machine identifiers unchanged. Do this automatically without external translation.
- Run again on the same input with `--lang fr --brief draft.json --out audit-02`. Verify language, decision, sample size, evidence and links. Reports are written to a new folder as report.md, report.html and report.json. Never overwrite an existing report.
- Run offline tests with `python3 -B -m unittest discover -s "$S/scripts" -p "test_*.py"` or use the equivalent Windows launcher.

## Primary references

- [Search Analytics API](https://developers.google.com/webmaster-tools/v1/searchanalytics/query)
- [Pagination and coverage](https://developers.google.com/webmaster-tools/v1/how-tos/all-your-data)
- [Traffic drop diagnosis](https://developers.google.com/search/docs/monitor-debug/debugging-search-traffic-drops)
