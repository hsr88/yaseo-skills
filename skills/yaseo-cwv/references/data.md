# Measurement input and localized reports

[Run an audit](#run-an-audit) · [Language](#match-the-language-of-the-request) · [Public data](#fetch-public-data) · [Offline files](#offline-files) · [Local test](#optional-local-test) · [References](#references-and-checks)

## Run an audit

Use Python 3.10+ and the standard library. Point S at the directory containing SKILL.md. Keep measurement files, temporary translations and reports in the task's working directory, outside the skill.

Windows PowerShell (use python instead of py -3 if appropriate)

~~~powershell
py -3 "$S\scripts\audit.py" ".\after.json" --before ".\before.json" --lang en --out ".\audit-02"
~~~

Linux and macOS

~~~sh
python3 "$S/scripts/audit.py" after.json --before before.json --lang pl --out audit-02
~~~

Select the actual language from the conversation for every platform. Omit --before for a single file. Without --out the script prints Markdown. With --out it creates a fresh directory containing report.html, report.md and report.json. The JSON is a summary. Keep the original raw data for the next comparison. Input limit is 64 MiB per measurement.

## Match the language of the request

- The agent determines the language from the user's own instructions. A standalone command without --lang defaults to English. Use valid language tags such as en, pl-PL, es, de, fr-CA or zh-Hant.
- For English and Polish, pass --lang directly. For any other language, first collect just the messages used for this report, as in this French example.

~~~sh
python3 "$S/scripts/audit.py" after.json --before before.json --lang fr --template needed.json
~~~

- Read needed.json and create a private temporary copy translated.json yourself. Translate all values in strings naturally into the target language, keeping keys, language tag and placeholders like {scope}, {metric} and {days} intact. Keep each translation on one line. Adjust decimal to "." or "," when appropriate. Do not send anything to a translation service. The template contains no user measurements.
- Rerun on the same inputs with the translated file. Do not deliver the template or raw English fallback as a localized report.

~~~sh
python3 "$S/scripts/audit.py" after.json --before before.json --lang fr --translations translated.json --out audit-fr
~~~

- Verify the HTML lang, heading, recommendation and Markdown output. JSON uses invariant metric fields and numerical values. Report text follows the requested language. Raw comments, profile labels, identifiers and selectors are source data. Keep identifiers intact. If a human note in the source language needs translation, translate its prose in a temporary input copy. Keep the originals and avoid changing any matching criteria. Handle validation failures yourself. Explain problems in the user's language.

## Fetch public data

Use an approved public URL. Select mobile or desktop. Keep sensitive URLs, order identifiers and credentials private. Read keys from the environment, never print them. PSI_API_KEY is optional. CRUX_API_KEY is required for direct CrUX access. No key is required for offline imports.

~~~sh
python3 "$S/scripts/fetch.py" https://example.com/ --service psi --device mobile --out psi.json
python3 "$S/scripts/fetch.py" https://example.com/ --service crux --device mobile --out crux.json
python3 "$S/scripts/audit.py" crux.json --lang en
~~~

The fetcher saves selected measurements as yaSEO JSON. If the page has no record, --origin with CrUX returns a separate aggregate. PSI may lack field data. Prefer the CrUX response for collection dates and scope. When a complete request returns no INP, the fetcher flags assumed sample insufficiency. Check the source before applying the exception. If uncertain, remove inp_insufficient from a working copy and report incomplete data.

For HTTP 403 check access, for 429 wait before retrying. For redirects or different paths, separate the measurements and confirm the final URL. Skip fetching on a file-only request.

## Offline files

Read JSON from Lighthouse (audits), PSI v5 (lighthouseResult, loadingExperience, originLoadingExperience) or CrUX API queryRecord (record.metrics). Interpret history, CSV, HTML and raw DevTools traces separately. In PSI v5, integer CUMULATIVE_LAYOUT_SHIFT_SCORE.percentile uses hundredths. CrUX and yaSEO take decimal CLS. Keep 0 as a valid value. Verify URL, device and origin fallback. Do not infer missing dates or profiles.

For pasted numbers use this schema. The following values illustrate the file format only.

~~~json
{
  "yaseo": 1,
  "url": "https://shop.example/item",
  "device": "mobile",
  "notes": ["Synthetic example"],
  "field": {
    "source": "crux", "scope": "url", "statistic": "p75",
    "start": "2026-10-01", "end": "2026-10-28",
    "lcp_ms": 2950, "inp_ms": 165, "cls": 0.09
  },
  "lab": {
    "profile": "Production / mobile / profile A / cold cache",
    "runs": [
      {"lcp_ms": 2800, "breakdown_ms": [350, 1250, 900, 300],
       "element": "img.cover", "loading": "lazy", "cls": 0.07, "tbt_ms": 125},
      {"lcp_ms": 2710, "cls": 0.08, "tbt_ms": 90},
      {"lcp_ms": 2930, "cls": 0.06, "tbt_ms": 100}
    ]
  }
}
~~~

- Require url, device and at least one of field or lab. Durations use milliseconds. Omit unknown values or use null. Keep distinct populations separate.
- device accepts mobile, desktop, tablet, all or unknown. Prepare one input per device.
- field.source accepts crux, psi, rum or gsc. scope is url, origin or group. Use group_id for every group. Reserve gsc for a CWV group. If only a group status is available, describe it without fabricating numbers. Use segment to separate filters, app versions or cohorts.
- Accept only p75 field values. start and end are optional ISO dates. Set inp_insufficient=true only for confirmed insufficient INP samples in PSI or CrUX.
- lab.runs accepts 1–100 runs. Record hardware, tool, CPU, network, viewport, cache and scenario in profile. Put the release ID in notes. Optional fields include ttfb_ms, longest_task_ms, interaction_ms, event, interaction_target, shifted and priority. breakdown_ms contains TTFB, resource load delay, resource load duration and element render delay. The sum must match that run's LCP within 5 ms.
- Check machine load, session and geography beyond the automatic Lighthouse profile. Never invent a profile to force a comparison. Stripped URL parameters prevent path comparisons. Review paths, group names, notes and selectors for private information before sharing.

## Optional local test

Use an isolated environment with Python Playwright 1.48+ and compatible Chromium. If needed, use `python3 -m pip install "playwright>=1.48"` and `python3 -m playwright install chromium` inside an appropriate project environment. Leave global configuration alone.

~~~sh
python3 "$S/scripts/probe.py" http://localhost:3000/ --runs 5 --device mobile --out local.json
python3 "$S/scripts/audit.py" local.json --lang en --out local-report
~~~

Use only trusted, disposable previews on localhost, 127.0.0.1 or [::1] without real actions or personal data. Only same-origin GET and HEAD requests are allowed. This filter cannot isolate hostile pages. Inspect blocked request counts. Missing resources affect fidelity. Fresh contexts do not clear OS or server caches. Touch and viewport settings do not emulate mobile hardware performance. The observation window defaults to 3000 ms after load. Set --wait-ms from 1000 to 30000.

Use --click "#showInfo" only after confirming a harmless, single button of type button, outside forms, selected by #id or .class. The longest observed pointerdown, pointerup or click is a diagnostic sample. It cannot represent an entire session. CLS covers only the test window and main document.

## References and checks

[PSI assessment](https://developers.google.com/speed/docs/insights/v5/about) · [CrUX API](https://developer.chrome.com/docs/crux/api) · [PSI API](https://developers.google.com/speed/docs/insights/v5/get-started) · [GSC groups](https://support.google.com/webmasters/answer/9205520) · [Playwright](https://playwright.dev/python/docs/emulation)

Run `python3 -B -m unittest discover -s "$S/scripts" -p "test_*.py"` and `node --test "$S/scripts/test_observe.cjs"` (Node 18+) offline after algorithm changes.
