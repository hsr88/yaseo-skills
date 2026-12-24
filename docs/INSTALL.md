# Install yaSEO Skills

[Back to the ten skills](../README.md) · [Polski](INSTALL.pl.md) · [Get v1.0.0](https://github.com/hsr88/yaseo-skills/releases/tag/v1.0.0)

**Which folder?** Open the folder of the site you want to audit in Codex. For a test, a new empty project is fine. A project install puts the skills in `.agents/skills/` inside that folder. It leaves the rest of your projects alone.

**Private access.** While the repository is private, use a GitHub account that can open [the repository](https://github.com/hsr88/yaseo-skills). Your browser session and your terminal may use different accounts. If the terminal cannot access the repo, try the [manual installation](#manual-installation). Never paste access tokens into a chat or a command.

## Start with Codex

1. Open your project in Codex and start a chat.
2. Copy the install message from [the first option in the README](../README.md#install-in-your-project). Check which project Codex will change before approving any edits.
3. After installation, open a fresh chat in that project. Type `$yaseo` to see suggestions. In the CLI or IDE, you can also use `/skills`.
4. Choose `yaseo-gsc` and try the [offline demo](#check-that-it-works).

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

If a private clone fails, run `git ls-remote https://github.com/hsr88/yaseo-skills.git HEAD`. A commit ID means Git can read the repository. With [GitHub CLI](https://cli.github.com/) you can check your account with `gh auth status` and sign in through `gh auth login --web`. Use the same environment as Codex.

## Installation options

Choose one command. The first run of `npx` may ask to download the [skills CLI](https://github.com/vercel-labs/skills). To review the selection interactively, omit `--yes`. Back up any changes to existing yaSEO folders before reinstalling.

**All ten in this project** · Follows the default branch.

```sh
npx skills add hsr88/yaseo-skills --agent codex --skill "*" --yes
```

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

This method needs no Node.js or Git. The audit scripts still need Python 3.10 or later.

1. Open [Releases](https://github.com/hsr88/yaseo-skills/releases/tag/v1.0.0). Under **Assets**, download **yaseo-skills-v1.0.0.zip**. The optional `SHA256SUMS.txt` file lets you verify the download.
2. Extract the ZIP to an empty folder. You will see ten folders beginning with `yaseo-`. If you picked GitHub's **Source code (zip)** instead, open the extracted repository and look inside `skills/`.
3. In your project, create `.agents` and then `skills` inside it if necessary. Show hidden folders on macOS with **Command + Shift + .** or in Linux file managers with **Ctrl + H**.
4. Copy the ten folders into `.agents/skills/`, or choose just one. Keep each complete folder, including its `LICENSE`, `references` and `scripts`. Preserve unrelated skills.
5. Check that `.agents/skills/yaseo-gsc/SKILL.md` exists if you installed Search Console. Avoid an extra `skills/` layer. Reopen Codex in this project.

## Check that it works

Paste this into Codex.

```text
$yaseo-gsc Use the sample in references/example.json inside this skill.
Work offline. Compare clicks for “boots”, explain the CTR change and tell
me what the data cannot establish about “winter boots”.
```

Look for **100 → 45 clicks**, **10% → 5% CTR**, and a missing comparison for the second query. The two components of the loss are 10 clicks from lower impressions and 45 from lower CTR. The data alone cannot establish the cause. [See the rendered example](demo/README.md).

## Troubleshooting

| Symptom | Next step |
| --- | --- |
| `npx` is missing or PowerShell blocks `npx.ps1` | Check Node.js and npm. Try `npx.cmd` instead of `npx` on Windows. |
| GitHub returns 404 or an authentication error | Verify repository access in the browser and the terminal. The ZIP is an alternative if only the browser is signed in. |
| Codex cannot find a skill | Confirm the project path, the complete skill folder and the presence of `SKILL.md`. Restart Codex if needed. |
| A skill appears twice | Check for both project and global copies. Back up local edits before removing any duplicate. |
| No Search Console or GA4 results | Authorize the correct property separately or provide an export. The demo needs no connection. |
| A report folder already exists | Choose a new output directory to keep the previous results. |

## Other first tasks

- `$yaseo-cwv Compare the two supplied Lighthouse files and flag any test conditions that changed.`
- `$yaseo-content Use my page inventory to identify two competing articles and check whether their search intent differs.`
- `$yaseo-technical Check the canonicals and robots directives in this project. Report findings without editing files.`

## For maintainers

From a source checkout, run `python3 -B tools/check.py` or `py -3 -B tools/check.py` on Windows. This checks the licenses, runs Python and Node tests and generates 20 temporary report sets. Add `--installed "/path/to/project/.agents/skills"` to compare an existing installation. The [automated checks](../.github/workflows/checks.yml) also test installation and the [release ZIP builder](../tools/build_release.py).

[Codex skills](https://developers.openai.com/codex/skills/) · [Skills CLI](https://github.com/vercel-labs/skills) · [License](../LICENSE)
