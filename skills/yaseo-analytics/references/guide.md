# yaSEO Analytics guide

## Inputs and checks

Provide property, timezone, before and after inclusive ISO date pairs. Supply rows or checks. Set definition_stable=true only after verifying that key event names, counting settings and definitions were consistent. Keep limitations as a list of known constraints. The script withholds event deltas if uncertain.

Each aggregate row uses period, a sanitized landing path, session channel, sessions, engaged sessions (engaged) and key event count (events). Engagement rate and events per session are ratios. Neither estimates unique conversions. Use one row per period, channel and path. For a test supply action (a synthetic ID), event, stage (dataLayer, tag, network, debug or backend), expected and observed. Expectations depend on the chosen consent scenario. Test stages separately.

Prefer a connected reader. If an authorized, short-lived Google read-only token is already present in YASEO_GOOGLE_ACCESS_TOKEN, run `python3 scripts/google_read.py --property 123456789 --end 2026-10-26 --days 28 --out data.json` with the confirmed ID and completed date. This adapter requests landingPage and sessionDefaultChannelGroup plus sessions, engagedSessions and keyEvents. It starts with an unconfirmed definition and flags known limitations. Inspect the returned metadata and confirm any missing timezone before interpreting it. For event-specific counts request a separate event report rather than adding an event filter to the session denominator.

## Running the bundled tool

Use Python 3.10+ without additional packages. Resolve S to the absolute skill directory. Keep all generated data outside the skill. In PowerShell, use `py -3 "$S\scripts\audit.py" input.json --lang en --out audit-01`. On Linux and macOS, use `python3 "$S/scripts/audit.py" input.json --lang pl --out audit-01`. Adapt the language tag to the request.

- The script accepts UTF-8 JSON up to 64 MiB. For CSV or TSV, map actual header names explicitly to the documented fields with the standard library. Check delimiter, date format, percentages and decimal separator before converting. Avoid formula execution. Preserve missing values. If an input is unsupported, explain the missing fields and still examine the available evidence.
- Omit --out for an initial console review. Inspect report.json for all records and signals. HTML and Markdown show up to 100 findings, ordered by triage level. The examples are fictitious and use reserved domains.
- To customize a file, run the same command with `--lang fr --template draft.json` instead of --out. Replace fr with the chosen language. Keep lang, field names, message IDs and the order of the ui array. Translate all ui and messages values yourself into the target language. English and Polish are built in. Write decision and a short next_steps list in that language, based on the actual results. Keep evidence and machine identifiers unchanged. Do this automatically without external translation.
- Run again on the same input with `--lang fr --brief draft.json --out audit-02`. Verify language, decision, sample size, evidence and links. Reports are written to a new folder as report.md, report.html and report.json. Never overwrite an existing report.
- Run offline tests with `python3 -B -m unittest discover -s "$S/scripts" -p "test_*.py"` or use the equivalent Windows launcher.

## Primary references

- [GA4 reporting API](https://developers.google.com/analytics/devguides/reporting/data/v1/rest/v1beta/properties/runReport)
- [Dimensions and metrics](https://developers.google.com/analytics/devguides/reporting/data/v1/api-schema)
- [Data layer](https://developers.google.com/tag-platform/devguides/datalayer)
- [DebugView](https://support.google.com/analytics/answer/9191807?hl=en)
