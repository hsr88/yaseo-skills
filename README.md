# yaSEO Skills

**10 free SEO skills for Codex** · [Polski](README.pl.md) · [yaSEO](https://yaseo.app/) · [Skills CLI](https://github.com/vercel-labs/skills) · [Free & Source-Available](LICENSE)

Find out why a page lost clicks, test a slow template, or decide which articles to merge. Each skill ships with its own instructions, Python scripts, reference material and offline tests. Install the set or pick one.

## Install in your project

Open a terminal in your project. Use Node.js 22.20+ with npm and Git for the installer, and Python 3.10+ for the analysis scripts. The same command works in PowerShell, Bash and zsh.

```sh
npx skills add hsr88/yaseo-skills --agent codex --skill "*" --yes
```

This targets Codex in the current project. Add `-g` to install for your user account instead. To review the selection before installing, omit `--yes`. If PowerShell blocks the npm script launcher, use `npx.cmd` in place of `npx`.

<details>
<summary>Preview the list, install one skill, or use a local checkout</summary>

List available skills without installing.

```sh
npx skills add hsr88/yaseo-skills --list
```

Install Search Console only.

```sh
npx skills add hsr88/yaseo-skills --agent codex --skill yaseo-gsc --yes
```

If you downloaded the repository, run this from a project next to the extracted `yaseo-skills` folder. Adjust the relative path as needed.

```sh
npx skills add ../yaseo-skills --agent codex --skill "*" --yes
```

</details>

## Try it in Codex

Type `$` to choose a skill. If the list stays empty after installation, restart Codex in the target project. The instructions are in English. Replies follow your language, with English as the fallback.

> $yaseo-gsc Compare the last two complete 28-day periods for my site. Which landing pages lost the most clicks? Separate changes in impressions from changes in CTR. Give me the first three checks to run.

> $yaseo-cwv Compare the two attached Lighthouse exports. Did mobile LCP improve? Flag any change in the test setup that weakens the comparison.

> $yaseo-content Look for pages that answer the same question. Show the evidence for merging each pair and identify the pages that should stay separate.

## Pick a skill

| Skill | Question it helps answer |
| --- | --- |
| [`yaseo-gsc`](skills/yaseo-gsc/SKILL.md) | Which queries and pages explain a loss of organic clicks? |
| [`yaseo-analytics`](skills/yaseo-analytics/SKILL.md) | Did organic sessions or key events fall, and what tracking issues should I check? |
| [`yaseo-technical`](skills/yaseo-technical/SKILL.md) | Do robots directives, canonicals or rendered pages send conflicting signals? |
| [`yaseo-cwv`](skills/yaseo-cwv/SKILL.md) | What do field data and lab measurements tell me about LCP, INP and CLS? |
| [`yaseo-content`](skills/yaseo-content/SKILL.md) | Which pages should I update, merge or leave alone? |
| [`yaseo-aeo-geo`](skills/yaseo-aeo-geo/SKILL.md) | When do observed AI answers mention or cite my brand? |
| [`yaseo-gap`](skills/yaseo-gap/SKILL.md) | Which topics do competitors cover that fit my audience? |
| [`yaseo-programmatic`](skills/yaseo-programmatic/SKILL.md) | Which template or dataset issues should I fix before a large rollout? |
| [`yaseo-local`](skills/yaseo-local/SKILL.md) | Where do hours, addresses or contact details disagree across locations? |
| [`yaseo-international`](skills/yaseo-international/SKILL.md) | Are language versions linked correctly through hreflang and canonicals? |

## Run an offline example

From a checkout of this repository, try the [synthetic Search Console dataset](skills/yaseo-gsc/references/example.json). No account or API key is needed. Use a fresh output folder for each run.

**PowerShell**

```powershell
py -3 skills/yaseo-gsc/scripts/audit.py skills/yaseo-gsc/references/example.json --lang en --out reports/demo-en
```

**macOS or Linux**

```sh
python3 skills/yaseo-gsc/scripts/audit.py skills/yaseo-gsc/references/example.json --lang en --out reports/demo-en
```

Open `reports/demo-en/report.html`. The same folder contains Markdown and JSON. For the sample query **boots**, clicks fall from 100 to 45. At the old CTR, fewer impressions account for 10 of the 55 lost clicks. The remaining 45 reflect the lower CTR. Check the mix of results and snippets before assigning a cause.

## Data and access

- Installation grants no access to Google accounts. The agent can use an existing authorized connection or work with exports. Confirm the property, date range and filters. Keep client exports, credentials and reports outside version control.
- The [Search Console](skills/yaseo-gsc/references/guide.md) and [GA4](skills/yaseo-analytics/references/guide.md) guides cover supported inputs and optional read-only adapters. The offline scripts use the Python standard library.
- The [Core Web Vitals guide](skills/yaseo-cwv/references/data.md) covers local files, public Google lookups and an optional Playwright/Chromium probe for trusted local previews. Only submit approved public URLs to external services.
- Each audit supports HTML, Markdown and JSON. English and Polish report text is built in. Other languages use the translation workflow in the corresponding guide.

## Verify the bundle

From the repository root, run `py -3 tools/check.py` on Windows or `python3 tools/check.py` on macOS and Linux. The offline check verifies the 11 license files, runs Python and Node tests and generates English and Polish reports for all ten skills in a temporary directory. Add `--installed "/path/to/project/.agents/skills"` to compare each installed file with this checkout.

## License

[yaSEO Community License 1.0](LICENSE) · Copyright © 2026 Krystian Welcel · [yaSEO.app](https://yaseo.app/)

| What you want to do | Terms |
| --- | --- |
| Use or modify the skills for your own projects, business or agency | Free |
| Charge a client for an audit, consulting, implementation or a branded report | Allowed. Ordinary reports need no yaSEO credit. |
| Share a skill or publish a fork for free | Include the full license with each skill, keep the original credit and notices, and describe your changes. |
| Sell copies, include them in a paid bundle or charge for access to the skills | Requires prior written permission, including for renamed or modified versions retaining substantial protected parts. |

You may credit your changes. Keep the original authorship clear and avoid implying an official relationship with yaSEO. The [full license](LICENSE) governs the use of these files. Each skill includes its own copy.
