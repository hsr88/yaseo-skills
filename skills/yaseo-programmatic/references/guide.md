# yaSEO Programmatic SEO guide

## Inputs and checks

Use as_of, max_age_days, required field names and up to 500 page records per run. Each page requires an id, intended absolute url, specific task, fields object and rendered main body. Use source and verified (ISO date), linked and useful flags, a concrete unique_value and optional doorway flag. Missing trust or utility evidence holds a page. Supply slots as literal labels to mask before comparison. Omit boilerplate from body. Keep field values such as zero distance when valid. A zero value never proves quality.

The script uses three-word shingle Jaccard similarity after removing differences in supplied slots. Default similarity threshold 0.85 is a configurable screening heuristic. Short copy and shared data layouts require manual review. Equality of URLs preserves paths and parameters except fragments. Verify platform-specific rewrites separately. Same task means identical normalized labels. Results mean hold or pilot_candidate only, never automatic approval. Treat a pilot as a reviewed sample. Require separate authorization for bulk publishing.

## Running the bundled tool

Use Python 3.10+ without additional packages. Resolve S to the absolute skill directory. Keep all generated data outside the skill. In PowerShell, use `py -3 "$S\scripts\audit.py" input.json --lang en --out audit-01`. On Linux and macOS, use `python3 "$S/scripts/audit.py" input.json --lang pl --out audit-01`. Adapt the language tag to the request.

- The script accepts UTF-8 JSON up to 64 MiB. For CSV or TSV, map actual header names explicitly to the documented fields with the standard library. Check delimiter, date format, percentages and decimal separator before converting. Avoid formula execution. Preserve missing values. If an input is unsupported, explain the missing fields and still examine the available evidence.
- Omit --out for an initial console review. Inspect report.json for all records and signals. HTML and Markdown show up to 100 findings, ordered by triage level. The examples are fictitious and use reserved domains.
- To customize a file, run the same command with `--lang fr --template draft.json` instead of --out. Replace fr with the chosen language. Keep lang, field names, message IDs and the order of the ui array. Translate all ui and messages values yourself into the target language. English and Polish are built in. Write decision and a short next_steps list in that language, based on the actual results. Keep evidence and machine identifiers unchanged. Do this automatically without external translation.
- Run again on the same input with `--lang fr --brief draft.json --out audit-02`. Verify language, decision, sample size, evidence and links. Reports are written to a new folder as report.md, report.html and report.json. Never overwrite an existing report.
- Run offline tests with `python3 -B -m unittest discover -s "$S/scripts" -p "test_*.py"` or use the equivalent Windows launcher.

## Primary references

- [Spam policies](https://developers.google.com/search/docs/essentials/spam-policies)
- [Generative AI content](https://developers.google.com/search/docs/fundamentals/using-gen-ai-content)
- [Helpful content](https://developers.google.com/search/docs/fundamentals/creating-helpful-content)
