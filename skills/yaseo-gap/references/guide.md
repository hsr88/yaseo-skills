# yaSEO Competitor Gap guide

## Inputs and checks

Use one snapshot per run. Set domain and competitors to disjoint bare host scopes. Provide market, language, device, source, date (ISO) and depth. Include one entry per normalized query. Use fit high, medium, low or exclude, a short intent, and results containing absolute URL and positive rank. Mark checked=true only when the site's presence through the specified depth has been verified. Omission defaults to unknown. candidate is an actual existing owned URL. competitor_brand is an optional boolean. Include volume only if known for that same geography, source and period.

Records show the best observed position per domain and the rivals ahead. Sorting uses business fit, then number of rivals ahead, then volume when available. It is not a forecast. Scripts cannot validate the source's coverage or claim positions beyond its depth. Inspect a representative result from each proposed cluster before prioritizing it.

## Running the bundled tool

Use Python 3.10+ without additional packages. Resolve S to the absolute skill directory. Keep all generated data outside the skill. In PowerShell, use `py -3 "$S\scripts\audit.py" input.json --lang en --out audit-01`. On Linux and macOS, use `python3 "$S/scripts/audit.py" input.json --lang pl --out audit-01`. Adapt the language tag to the request.

- The script accepts UTF-8 JSON up to 64 MiB. For CSV or TSV, map actual header names explicitly to the documented fields with the standard library. Check delimiter, date format, percentages and decimal separator before converting. Avoid formula execution. Preserve missing values. If an input is unsupported, explain the missing fields and still examine the available evidence.
- Omit --out for an initial console review. Inspect report.json for all records and signals. HTML and Markdown show up to 100 findings, ordered by triage level. The examples are fictitious and use reserved domains.
- To customize a file, run the same command with `--lang fr --template draft.json` instead of --out. Replace fr with the chosen language. Keep lang, field names, message IDs and the order of the ui array. Translate all ui and messages values yourself into the target language. English and Polish are built in. Write decision and a short next_steps list in that language, based on the actual results. Keep evidence and machine identifiers unchanged. Do this automatically without external translation.
- Run again on the same input with `--lang fr --brief draft.json --out audit-02`. Verify language, decision, sample size, evidence and links. Reports are written to a new folder as report.md, report.html and report.json. Never overwrite an existing report.
- Run offline tests with `python3 -B -m unittest discover -s "$S/scripts" -p "test_*.py"` or use the equivalent Windows launcher.

## Primary references

- [Search performance](https://support.google.com/webmasters/answer/7576553?hl=en)
- [SEO fundamentals](https://developers.google.com/search/docs/fundamentals/seo-starter-guide)
- [Useful original content](https://developers.google.com/search/docs/fundamentals/creating-helpful-content)
