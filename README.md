![yaSEO Skills · 10 SEO skills for Codex](docs/assets/yaseo-skills.webp)

[**Polski**](README.pl.md) · [Installation guide](docs/INSTALL.md) · [Download ZIP](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/yaseo-skills-v1.0.0.zip) · [What's new](CHANGELOG.md) · [Tests](https://github.com/hsr88/yaseo-skills/actions/workflows/checks.yml) · [yaSEO](https://yaseo.app/)

# yaSEO Skills

Find out why a page lost clicks, which articles compete for the same query or what slows down a template. **Ten free skills for Codex** turn your data into an audit with evidence and next steps. Ask in your own language.

**[Free & Source-Available](LICENSE)** · Use the skills for paid client work. Selling the skills or charging for access requires written permission.

## Install in your project

Choose **one** option. While the repository is private, sign in with a GitHub account that has access. You can try the first audit without connecting Google.

### 1 · Let Codex do it

Open your website's project in Codex. Copy this message into the chat.

```text
Install all 10 skills from https://github.com/hsr88/yaseo-skills
in this project only. Check Git, Node.js, npm and Python first.
Use the installation command in the repository README.
Preserve my existing skills and stop before replacing local changes.
Verify the 10 yaSEO folders in .agents/skills and their licenses.
If GitHub needs authorization, tell me how to sign in without sharing a token.
```

### 2 · Use the terminal

In your project folder, run this in PowerShell, Bash or zsh. You'll need Git, Node.js 22.20+ with npm, and Python 3.10+ for the audit scripts.

```sh
npx skills add hsr88/yaseo-skills --agent codex --skill "*" --yes
```

[Install a single skill, pin a version or install for all projects](docs/INSTALL.md#installation-options)

### 3 · Install manually

[Download the v1.0.0 ZIP](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/yaseo-skills-v1.0.0.zip). Extract it and copy the ten `yaseo-*` folders into `.agents/skills/` inside your project. Keep each folder intact. [Step-by-step instructions](docs/INSTALL.md#manual-installation)

## Try your first audit

In Codex, type `$`, select `yaseo-gsc` and send the following request. If the skill is missing, reopen Codex in the same project.

```text
$yaseo-gsc Run an offline demo using only this skill's references/example.json.
Explain the change in clicks for “boots”. Separate the effects of impressions
and CTR, flag missing data and give me one thing to check next.
```

**Expected result** · Clicks for “boots” fell from 100 to 45. Lower impressions account for 10 lost clicks at the old CTR. The drop in CTR from 10% to 5% accounts for the remaining 45. The data for “winter boots” covers only one period.

[![Example of a Search Console audit showing 55 lost clicks and a missing comparison](docs/assets/gsc-en.png)](docs/demo/README.md)

*Screenshot of the actual HTML report, using synthetic data and a sample analyst brief.* [Reproduce the example](docs/demo/README.md)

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

## Use your own data

Connect your authorized data sources in your agent or supply exports. Installation grants no access to Google accounts. Confirm the property and dates before an audit. Keep client files, credentials and reports outside Git.

- [Search Console inputs](skills/yaseo-gsc/references/guide.md) and [Analytics inputs](skills/yaseo-analytics/references/guide.md) cover exports and optional read-only adapters.
- [Core Web Vitals](skills/yaseo-cwv/references/data.md) supports saved measurements and optional live checks. Use only approved public URLs for external lookups.
- Reports include HTML, Markdown and JSON. English and Polish are built in. Other languages use the translation workflow in the corresponding guide.

[More examples, troubleshooting and local tests](docs/INSTALL.md) · [Release history](CHANGELOG.md)

## License

[yaSEO Community License 1.0](LICENSE) · Copyright © 2026 Krystian Welcel · [yaSEO.app](https://yaseo.app/)

| What you want to do | Terms |
| --- | --- |
| Use or modify the skills for your own projects, business or agency | Free |
| Charge a client for an audit, consulting, implementation or a branded report | Allowed. Ordinary reports need no yaSEO credit. |
| Share a skill or publish a fork for free | Include the full license with each skill, keep the original credit and notices, and describe your changes. |
| Sell copies, include them in a paid bundle or charge for access to the skills | Requires prior written permission, including for renamed or modified versions retaining substantial protected parts. |

You may credit your changes. Keep the original authorship clear and avoid implying an official relationship with yaSEO. The [full license](LICENSE) governs the use of these files. Each skill includes its own copy.
