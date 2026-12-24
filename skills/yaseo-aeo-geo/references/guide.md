# yaSEO AI Visibility guide

## Inputs and checks

Each observation requires engine, surface, locale, market, wave, prompt_id, unique run_id, date, state. In surface include the model version, mode and account context if they vary. Use answer, no_answer or error. For answer provide the answer body without a source appendix. citations is a list of resolved URLs. [] means the list was examined and no citations were present. Omit for an inaccessible list. Only set accuracy to correct or incorrect after verification. Otherwise omit or use unverified.

Aliases are case-insensitive word-boundary candidates. Owned domains use exact hosts or subdomains. Supply the precise tenant host on a shared platform. Each run counts at most once per measure. Answer rate excludes errors. Mention rate uses actual answers. Citation rate uses answers with observable source lists. The script flags samples under three answers to encourage replication. No panel supports a market-wide claim. Avoid averaging rates from cohorts with different denominators. Only compare matching prompts, providers, settings and waves.

## Running the bundled tool

Use Python 3.10+ without additional packages. Resolve S to the absolute skill directory. Keep all generated data outside the skill. In PowerShell, use `py -3 "$S\scripts\audit.py" input.json --lang en --out audit-01`. On Linux and macOS, use `python3 "$S/scripts/audit.py" input.json --lang pl --out audit-01`. Adapt the language tag to the request.

- The script accepts UTF-8 JSON up to 64 MiB. For CSV or TSV, map actual header names explicitly to the documented fields with the standard library. Check delimiter, date format, percentages and decimal separator before converting. Avoid formula execution. Preserve missing values. If an input is unsupported, explain the missing fields and still examine the available evidence.
- Omit --out for an initial console review. Inspect report.json for all records and signals. HTML and Markdown show up to 100 findings, ordered by triage level. The examples are fictitious and use reserved domains.
- To customize a file, run the same command with `--lang fr --template draft.json` instead of --out. Replace fr with the chosen language. Keep lang, field names, message IDs and the order of the ui array. Translate all ui and messages values yourself into the target language. English and Polish are built in. Write decision and a short next_steps list in that language, based on the actual results. Keep evidence and machine identifiers unchanged. Do this automatically without external translation.
- Run again on the same input with `--lang fr --brief draft.json --out audit-02`. Verify language, decision, sample size, evidence and links. Reports are written to a new folder as report.md, report.html and report.json. Never overwrite an existing report.
- Run offline tests with `python3 -B -m unittest discover -s "$S/scripts" -p "test_*.py"` or use the equivalent Windows launcher.

## Primary references

- [Google AI search guidance](https://developers.google.com/search/docs/appearance/ai-features)
- [Generative AI performance report](https://support.google.com/webmasters/answer/16984139)
- [People-first content](https://developers.google.com/search/docs/fundamentals/creating-helpful-content)
