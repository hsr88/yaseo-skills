# Install yaSEO Skills

[Back to the ten skills](../README.md) · [Polski](INSTALL.pl.md) · [Get v1.0.0](https://github.com/hsr88/yaseo-skills/releases/tag/v1.0.0)

Choose [Codex, Claude Code or Cursor](#project-setup) or [Claude.ai in a browser](#claudeai). The first audit uses bundled sample data. To use your own data, authorize a connection in your chosen app or provide an export.

**Repository access** · While the repo is private, use a GitHub account that can open [the project](https://github.com/hsr88/yaseo-skills). If only your browser has access, try [manual installation](#manual-installation). Never paste access tokens into a chat or a command.

## Project setup

Open the folder of the site you want to audit. An empty project works for a trial. The default installation affects only that project. Choose [an install prompt](#ask-your-agent), [one command](#installation-options) or [the full ZIP](#manual-installation).

| App | Folder inside your project | How to start the sample audit |
| --- | --- | --- |
| Codex | `.agents/skills/` | Type `$yaseo` and select `yaseo-gsc`. |
| Claude Code | `.claude/skills/` | Type `/yaseo-gsc`, a space and your request. |
| Cursor | `.agents/skills/` | Type `/` in Agent chat and search for `yaseo-gsc`. |

Codex and Cursor share a folder. If you already have yaSEO there, check for the skills in a fresh chat before reinstalling. When installing for all three apps, the installer may link `.claude/skills/` to the shared files. Keep both directories.

## Ask your agent

Open the project and paste this message into Codex, Claude Code or Cursor. Check the working directory before approving the command.

```text
Install all 10 skills from https://github.com/hsr88/yaseo-skills
in this project only. Check Git, Node.js, npm and Python first.
Use the command in the README for my current app. If you cannot
tell whether I use Codex, Claude Code or Cursor, ask me first.
Preserve existing skills and stop before replacing local changes.
Check all 10 yaSEO folders for SKILL.md and LICENSE.
If GitHub needs authorization, show me how to sign in without sharing tokens.
```

## Terminal setup

- **Windows** · Open the project in File Explorer. Right-click a blank area and choose **Open in Terminal**. Use PowerShell.
- **macOS or Linux** · Open a terminal in your project folder. Use `pwd` to see the current folder.
- **Tools** · Install [Node.js](https://nodejs.org/en/download) 22.20+ with npm, [Git](https://git-scm.com/downloads) and [Python](https://www.python.org/downloads/) 3.10+ for analysis. Close and reopen your terminal after installing them.

Check your versions. For Python, run `py -3 --version` on Windows or `python3 --version` on macOS and Linux.

```sh
node --version
npm --version
git --version
```

If a private clone fails, run `git ls-remote https://github.com/hsr88/yaseo-skills.git HEAD`. A commit ID means Git can read the repository. With [GitHub CLI](https://cli.github.com/) you can check your account with `gh auth status` and sign in through `gh auth login --web`. Use the same terminal environment as your agent.

## Installation options

Choose one command. The first run of `npx` may ask to download the [skills CLI](https://github.com/vercel-labs/skills). To review the selection interactively, omit `--yes`. Back up any changes to existing yaSEO folders before reinstalling.

**Codex**

```sh
npx skills add hsr88/yaseo-skills --agent codex --skill "*" --yes
```

**Claude Code**

```sh
npx skills add hsr88/yaseo-skills --agent claude-code --skill "*" --yes
```

**Cursor**

```sh
npx skills add hsr88/yaseo-skills --agent cursor --skill "*" --yes
```

**All three in one project**

```sh
npx skills add hsr88/yaseo-skills --agent codex claude-code cursor --skill "*" --yes
```

For these additional options, use `codex`, `claude-code` or `cursor` after `--agent`.

**Only Search Console** · Replace `yaseo-gsc` with another [skill name](../README.md#pick-a-skill) if needed.

```sh
npx skills add hsr88/yaseo-skills --agent codex --skill yaseo-gsc --yes
```

**Exact release** · Select version 1.0.0 even if newer changes land on the default branch.

```sh
npx skills add hsr88/yaseo-skills@v1.0.0 --agent codex --skill "*" --yes
```

**All projects for your user account** · This installs globally. Use it only if you want the same skills across projects.

```sh
npx skills add hsr88/yaseo-skills --agent codex --skill "*" --global --yes
```

**Preview without installing**

```sh
npx skills add hsr88/yaseo-skills --list
```

## Manual installation

This method works without Node.js or Git. Local audit scripts still need Python 3.10 or later.

1. Download [yaseo-skills-v1.0.0.zip](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/yaseo-skills-v1.0.0.zip). [SHA256SUMS.txt](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/SHA256SUMS.txt) contains the checksum for this bundle.
2. Extract the archive. It contains ten `yaseo-*` folders. If you have GitHub's automatic **Source code (zip)** archive, find those folders inside `skills/`.
3. Create `.agents/skills/` for Codex and Cursor or `.claude/skills/` for Claude Code inside your project. Show hidden folders on macOS with **Command + Shift + .** or in many Linux file managers with **Ctrl + H**.
4. Copy the complete folders you want, including `LICENSE`, `scripts` and `references`. Keep unrelated skills. Check for `.agents/skills/yaseo-gsc/SKILL.md` or `.claude/skills/yaseo-gsc/SKILL.md` and start a fresh chat in this project.

## Claude.ai

Use your browser without opening a terminal. Each archive contains one skill folder. Upload each separately. Use an account authorized to receive the files from this private project.

1. In **Settings → Capabilities**, enable **Create and edit files** or **Code execution and file creation**, depending on your layout. A workspace admin may need to allow skills and code execution.
2. Open the [ten-skill table](../README.md#pick-a-skill). Select **Get ZIP** on the row you want. For the demo, download [yaseo-gsc.zip](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/yaseo-gsc.zip). Keep the ZIP intact.
3. Open [Plugins](https://claude.ai/plugins) and choose **Add → Upload plugin**. If your sidebar shows **Customize**, use **Customize → Skills → + → Create skill → Upload a skill**.
4. Select the individual archive. Check that the skill is enabled under **Your plugins** or **Skills**. Start a new chat and try the request below. Repeat for any other skills you want.

If the upload fails, check for one top-level folder with a file such as `yaseo-gsc/SKILL.md`. The project bundle contains ten folders and is for manual project setup. [Checksums for all ten uploads](https://github.com/hsr88/yaseo-skills/releases/download/v1.0.0/SHA256SUMS-claude-ai.txt) · [Claude.ai help](https://support.claude.com/en/articles/12512180-use-skills-in-claude)

## Check that it works

Choose the skill using the [app table](#project-setup). In Claude.ai, just send this request.

```text
Use yaseo-gsc with only the references/example.json bundled with this skill.
Work offline. Compare clicks for “boots”, explain the CTR change and tell
me what the data cannot establish about “winter boots”.
```

Look for **100 → 45 clicks**, **10% → 5% CTR**, and a missing comparison for the second query. The two components of the loss are 10 clicks from lower impressions and 45 from lower CTR. The data alone cannot establish the cause. [See the rendered example](demo/README.md).

## Troubleshooting

| Symptom | Next step |
| --- | --- |
| `npx` is missing or PowerShell blocks `npx.ps1` | Check Node.js and npm. Try `npx.cmd` instead of `npx` on Windows. |
| GitHub returns 404 or an authentication error | Verify repository access in the browser and the terminal. The ZIP is an alternative if only the browser is signed in. |
| An app cannot find a skill | Check its project folder in the app table above. Verify `SKILL.md` and reopen the project. In Claude.ai check the uploaded skill is enabled. |
| A skill appears twice | Check for both project and global copies. Back up local edits before removing any duplicate. |
| No Search Console or GA4 results | Authorize the correct property separately or provide an export. The demo needs no connection. |
| A report folder already exists | Choose a new output directory to keep the previous results. |

## Other first tasks

- `Use yaseo-cwv. Compare the two supplied Lighthouse files and flag any test conditions that changed.`
- `Use yaseo-content. Use my page inventory to identify two competing articles and check whether their search intent differs.`
- `Use yaseo-technical. Check the canonicals and robots directives in this project. Report findings without editing files.`

## For maintainers

Run these commands from a source checkout. On Windows, replace `python3` with `py -3`.

```sh
python3 -B tools/check.py
python3 -B tools/test_install.py
python3 -B tools/build_release.py v1.0.0 --out dist
```

The first command checks licenses, code and reports. The second installs into clean projects, extracts individual ZIPs and generates English and Polish reports from each. The third needs fresh output paths in `dist/` and creates a project bundle, ten Claude.ai uploads and two checksum lists. [Automated checks](../.github/workflows/checks.yml) run on Windows and Linux. They require no model accounts and do not send packages to Claude.ai.

[Codex](https://developers.openai.com/codex/skills/) · [Claude Code](https://code.claude.com/docs/en/skills) · [Cursor](https://www.skills.sh/agent/cursor) · [Skills CLI](https://github.com/vercel-labs/skills) · [License](../LICENSE)
