![yaSEO Skills · 10 free SEO skills for Codex, Claude Code, Cursor and Claude.ai](docs/assets/yaseo-skills.webp)

[**Polski**](README.pl.md) · [Installation guide](docs/INSTALL.md) · [Claude.ai ZIPs](#pick-a-skill) · [Release v1.0.0](https://github.com/hsr88/yaseo-skills/releases/tag/v1.0.0) · [Tests](https://github.com/hsr88/yaseo-skills/actions/workflows/checks.yml) · [yaSEO](https://yaseo.app)

# yaSEO · 10 Free SEO Skills for Codex, Claude Code, Cursor and Claude.ai

[![Skill installs on skills.sh](https://skills.sh/b/hsr88/yaseo-skills)](https://skills.sh/hsr88/yaseo-skills)

Where did 55 search clicks go? Open the [sample Search Console report](docs/demo/README.md#english) and reproduce it with the included data. Download any skill without a yaSEO account or GitHub sign-in. Ask your agent in your own language.

The [yaSEO license](LICENSE) allows paid client audits. Selling the skills or charging for access requires written permission.

## Install in your project

**Using Claude.ai in a browser?** Jump to [upload a ZIP](#upload-a-zip-to-claudeai). The other three apps can load skills from your project folder.

Open PowerShell, Bash or zsh in your project folder. Use Git, Node.js 22.20+ with npm, and Python 3.10+ for the audit scripts. Run **one** command. Back up local edits to existing yaSEO folders before reinstalling.

### Codex

[Compare a product canonical before and after JavaScript runs](https://yaseo.app/seo-skills-for-codex) · [Two sample HTML files](docs/demo/codex/README.md)

```sh
npx skills add hsr88/yaseo-skills --agent codex --skill "*" --yes
```

### Claude Code

[Check both sides of a hreflang pair in a pull request](https://yaseo.app/seo-skills-for-claude-code).

```sh
npx skills add hsr88/yaseo-skills --agent claude-code --skill "*" --yes
```

### Cursor

[Trace a late LCP image to the component that renders it](https://yaseo.app/seo-skills-for-cursor).

```sh
npx skills add hsr88/yaseo-skills --agent cursor --skill "*" --yes
```

### All three in the same project

```sh
npx skills add hsr88/yaseo-skills --agent codex claude-code cursor --skill "*" --yes
```

**Prefer to skip the terminal?** [Ask your agent to install the skills](docs/INSTALL.md#ask-your-agent) or [download the bundle](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/yaseo-skills-v1.0.0.zip). Copy the extracted `yaseo-*` folders to `.agents/skills/` for Codex and Cursor or `.claude/skills/` for Claude Code. [Manual setup](docs/INSTALL.md#manual-installation) · [One skill or a specific release](docs/INSTALL.md#installation-options)

## Upload a ZIP to Claude.ai

[Pick a ZIP and explain a drop in Search Console clicks](https://yaseo.app/seo-skills-for-claude).

1. Select **Get ZIP** next to one of the [ten skills](#pick-a-skill). For the demo, start with [yaseo-gsc.zip](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/yaseo-gsc.zip).
2. In [Claude.ai](https://claude.ai/plugins), select **Plugins → Add → Upload plugin**. If your sidebar shows **Customize**, use **Customize → Skills → + → Create skill → Upload a skill**.
3. Upload the individual ZIP intact. Enable the skill and repeat for any others you want. [Settings and upload help](docs/INSTALL.md#claudeai)

## Try your first audit

Start a new chat. Choose `$yaseo-gsc` in Codex, type `/yaseo-gsc` in Claude Code or search for `yaseo-gsc` after typing `/` in Cursor's Agent chat. In Claude.ai, enable the skill and send this request directly.

```text
Use yaseo-gsc with only the references/example.json bundled with the skill.
Work offline. Explain the change in clicks for “boots”. Separate the effects
of impressions and CTR, flag missing data and give me one thing to check next.
```

**Expected result** · Clicks for “boots” fell from 100 to 45. Lower impressions account for 10 lost clicks at the old CTR. The drop in CTR from 10% to 5% accounts for the remaining 45. The data for “winter boots” covers only one period.

[![Example of a Search Console audit showing 55 lost clicks and a missing comparison](docs/assets/gsc-en.png)](docs/demo/README.md)

*Screenshot of the actual HTML report, using synthetic data and a sample analyst brief.* [Reproduce the example](docs/demo/README.md)

## Pick a skill

[Compare all 10 skills, data sources and sample reports](https://yaseo.app/skills).

| Skill | Question it helps answer | Claude.ai |
| --- | --- | --- |
| [`yaseo-gsc`](skills/yaseo-gsc/SKILL.md) | Which queries and pages explain a loss of organic clicks? | [Get ZIP](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/yaseo-gsc.zip) |
| [`yaseo-analytics`](skills/yaseo-analytics/SKILL.md) | Did organic sessions or key events fall, and what tracking issues should I check? | [Get ZIP](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/yaseo-analytics.zip) |
| [`yaseo-technical`](skills/yaseo-technical/SKILL.md) | Do robots directives, canonicals or rendered pages send conflicting signals? | [Get ZIP](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/yaseo-technical.zip) |
| [`yaseo-cwv`](skills/yaseo-cwv/SKILL.md) | What do field data and lab measurements tell me about LCP, INP and CLS? | [Get ZIP](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/yaseo-cwv.zip) |
| [`yaseo-content`](skills/yaseo-content/SKILL.md) | Which pages should I update, merge or leave alone? | [Get ZIP](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/yaseo-content.zip) |
| [`yaseo-aeo-geo`](skills/yaseo-aeo-geo/SKILL.md) | When do observed AI answers mention or cite my brand? | [Get ZIP](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/yaseo-aeo-geo.zip) |
| [`yaseo-gap`](skills/yaseo-gap/SKILL.md) | Which topics do competitors cover that fit my audience? | [Get ZIP](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/yaseo-gap.zip) |
| [`yaseo-programmatic`](skills/yaseo-programmatic/SKILL.md) | Which template or dataset issues should I fix before a large rollout? | [Get ZIP](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/yaseo-programmatic.zip) |
| [`yaseo-local`](skills/yaseo-local/SKILL.md) | Where do hours, addresses or contact details disagree across locations? | [Get ZIP](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/yaseo-local.zip) |
| [`yaseo-international`](skills/yaseo-international/SKILL.md) | Are language versions linked correctly through hreflang and canonicals? | [Get ZIP](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/yaseo-international.zip) |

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
