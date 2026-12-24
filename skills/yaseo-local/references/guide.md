# yaSEO Local SEO guide

## Inputs and checks

Supply locations with a non-sensitive id and type storefront, service_area, hybrid, online or unknown. Each verified object contains owner-confirmed public fields only. Use sources with short labels and the public fields observed. For service_area omit the address and supply the boolean address_visible instead. Optional listing_id must be a sanitized stable identifier. Missing fields are unverified, not automatic violations.

Use full phone numbers including country code. The comparison removes common formatting and understands leading 00 or +. It does not infer a country, apartment, extension or equivalent street abbreviation. Website comparison preserves paths and parameters, so verify campaign links and redirects manually. Use a consistent public category vocabulary. Hours require all seven local keys mo tu we th fr sa su and normalized interval strings. Verify holiday exceptions separately.

Optional performance contains before and after date windows with previous and current objects. Use calls, directions, website_clicks or views only for equivalent definitions. Changes with a zero baseline lack a relative rate. The output omits raw contact values. Verify that IDs and source labels do not reveal private data.

## Running the bundled tool

Use Python 3.10+ without additional packages. Resolve S to the absolute skill directory. Keep all generated data outside the skill. In PowerShell, use `py -3 "$S\scripts\audit.py" input.json --lang en --out audit-01`. On Linux and macOS, use `python3 "$S/scripts/audit.py" input.json --lang pl --out audit-01`. Adapt the language tag to the request.

- The script accepts UTF-8 JSON up to 64 MiB. For CSV or TSV, map actual header names explicitly to the documented fields with the standard library. Check delimiter, date format, percentages and decimal separator before converting. Avoid formula execution. Preserve missing values. If an input is unsupported, explain the missing fields and still examine the available evidence.
- Omit --out for an initial console review. Inspect report.json for all records and signals. HTML and Markdown show up to 100 findings, ordered by triage level. The examples are fictitious and use reserved domains.
- To customize a file, run the same command with `--lang fr --template draft.json` instead of --out. Replace fr with the chosen language. Keep lang, field names, message IDs and the order of the ui array. Translate all ui and messages values yourself into the target language. English and Polish are built in. Write decision and a short next_steps list in that language, based on the actual results. Keep evidence and machine identifiers unchanged. Do this automatically without external translation.
- Run again on the same input with `--lang fr --brief draft.json --out audit-02`. Verify language, decision, sample size, evidence and links. Reports are written to a new folder as report.md, report.html and report.json. Never overwrite an existing report.
- Run offline tests with `python3 -B -m unittest discover -s "$S/scripts" -p "test_*.py"` or use the equivalent Windows launcher.

## Primary references

- [Business Profile eligibility](https://support.google.com/business/answer/3038177?hl=en)
- [Local discovery](https://support.google.com/business/answer/7091?hl=en)
- [Local business markup](https://developers.google.com/search/docs/appearance/structured-data/local-business)
