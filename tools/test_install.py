"""Exercise the project installers, individual Claude.ai uploads, demos and docs."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from zipfile import ZipFile

from build_release import build
from check import NAMES, PYTHON, ROOT, SKILLS, require, smoke, validate, verify_install

CLI = "skills@1.12.2"
AGENTS = {"codex": ".agents", "claude-code": ".claude", "cursor": ".agents"}


def test_docs():
    for path in [ROOT / "README.md", ROOT / "README.pl.md", ROOT / "CHANGELOG.md",
                 *sorted((ROOT / "docs").rglob("*.md"))]:
        body = path.read_text(encoding="utf-8")
        if path.name in ("README.md", "README.pl.md") and path.parent == ROOT:
            prefix = "https://yaseo.app" + ("/pl" if path.name == "README.pl.md" else "")
            for platform in ("codex", "claude-code", "cursor", "claude"):
                require(f"({prefix}/seo-skills-for-{platform})" in body, f"Missing {platform} guide in {path}")
            for name in NAMES:
                require(f"/releases/download/v1.0.0/{name}.zip)" in body, f"Missing {name} link in {path}")
            for agent in AGENTS:
                require(f'--agent {agent} --skill "*" --yes' in body, f"Missing {agent} instructions in {path}")
        for link in re.findall(r"\]\(([^)]+)\)", body):
            if link.startswith(("https://", "#")):
                continue
            target = (path.parent / link.split("#", 1)[0]).resolve()
            require(target.is_relative_to(ROOT) and target.is_file(), f"Broken link {path} -> {link}")
    for lang in ("en", "pl"):
        asset = ROOT / "docs" / "assets" / f"gsc-{lang}.png"
        require(asset.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"), f"Invalid screenshot {asset}")
    require((ROOT / "docs/assets/yaseo-skills.webp").read_bytes()[8:12] == b"WEBP", "Invalid banner")


def test_codex_example(tmp, env):
    sample = ROOT / "docs/demo/codex"
    scripts = SKILLS / "yaseo-technical/scripts"
    url = "https://shop.example/mugs/blue"
    snapshot = tmp / "snapshot.json"
    subprocess.run(PYTHON + [scripts / "extract.py", "--url", url,
                             "--html", sample / "source.html", "--rendered", sample / "rendered.html",
                             "--out", snapshot], check=True, env=env)
    page = json.loads(snapshot.read_text(encoding="utf-8"))
    require(page["canonical"] == ["https://shop.example/mugs"] and page["rendered"]["canonical"] == [url],
            "Product example must show a category canonical changing to the product")
    data = tmp / "product.json"
    data.write_text(json.dumps({"start": url, "pages": [dict(page, status=200)]}), encoding="utf-8")
    target = tmp / "product-report"
    subprocess.run(PYTHON + [scripts / "audit.py", data, "--out", target, "--lang", "en"],
                   check=True, env=env, stdout=subprocess.DEVNULL)
    report = json.loads((target / "report.json").read_text(encoding="utf-8"))
    require(any(row["code"] == "js_canonical" for row in report["findings"]),
            "Sample must flag the changed canonical")


def test_demo(folder, out, env):
    for lang in ("en", "pl"):
        target = out / lang
        subprocess.run(PYTHON + [folder / "scripts/audit.py", folder / "references/example.json",
                                 "--lang", lang, "--brief", ROOT / "docs/demo" / f"brief-{lang}.json",
                                 "--out", target], check=True, env=env, stdout=subprocess.DEVNULL)
        record = json.loads((target / "report.json").read_text(encoding="utf-8"))
        boots = next(r for r in record["records"] if r["key"] == "boots")
        require((boots["delta_clicks"], boots["exposure_term"], boots["ctr_term"]) == (-55, -10, -45),
                f"{lang} example no longer matches the README")
        require(any(f["subject"] == "winter boots" and f["code"] == "only" for f in record["findings"]),
                "Missing comparison was lost")
        require(record["decision"] in (target / "report.html").read_text(encoding="utf-8"),
                "HTML does not show the demo decision")


def install(tmp, target, agents, skill, env):
    project = tmp / target
    subprocess.run(["git", "init", "-q", str(project)], check=True, env=env)
    npx = shutil.which("npx.cmd" if os.name == "nt" else "npx")
    require(npx, "Install Node.js with npm first")
    subprocess.run([npx, "--yes", CLI, "add", str(ROOT), "--agent", *agents, "--skill", skill, "--yes"],
                   check=True, cwd=project, env=env, timeout=120)
    for folder in sorted({AGENTS[agent] for agent in agents}):
        installed = project / folder / "skills"
        actual = {file.parent.name for file in installed.glob("*/SKILL.md")}
        require(actual == (set(NAMES) if skill == "*" else {skill}), f"Unexpected install at {installed}: {actual}")
        if skill == "*":
            verify_install(installed)
        else:
            compare_folder(SKILLS / skill, installed / skill)
        test_demo(installed / "yaseo-gsc", project / ("reports" + folder), env)


def compare_folder(source, target):
    def collect(path):
        return {p.relative_to(path): p.read_bytes() for p in path.rglob("*")
                if p.is_file() and "__pycache__" not in p.parts}
    require(collect(source) == collect(target), f"File mismatch in {target}")


def test_uploads(release, tmp, env):
    """Validate the actual files users upload, without calling a hosted assistant."""
    manifest = (release / "SHA256SUMS-claude-ai.txt").read_text(encoding="ascii").splitlines()
    require(len(manifest) == len(NAMES), "Expected one checksum per skill")
    for name in NAMES:
        archive = release / f"{name}.zip"
        digest = hashlib.sha256(archive.read_bytes()).hexdigest()
        require(f"{digest}  {archive.name}" in manifest, f"Checksum mismatch: {archive}")
        target = tmp / "uploads" / name
        expected = sorted(f"{name}/{p.relative_to(SKILLS / name).as_posix()}"
                          for p in (SKILLS / name).rglob("*") if p.is_file() and "__pycache__" not in p.parts)
        with ZipFile(archive) as source:
            require(source.namelist() == expected and source.testzip() is None, f"Unexpected layout: {archive}")
            source.extractall(target)
        folder = target / name
        validate(folder)
        compare_folder(SKILLS / name, folder)
        header = (folder / "SKILL.md").read_text(encoding="utf-8").split("---\n", 2)[1]
        # This project uses one JSON-quoted string for the YAML description.
        desc = next(line for line in header.splitlines() if line.startswith("description:"))
        description = json.loads(desc.split(":", 1)[1].strip())
        require(len(name) <= 64 and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name), f"Invalid name: {name}")
        require(isinstance(description, str) and 0 < len(description.strip()) <= 1024, f"Check {name} description")
        smoke(folder, target, env)
    print("PASS | 10 Claude.ai ZIPs | 10 licenses | 20 offline EN/PL report runs")


def main():
    test_docs()
    env = os.environ.copy()
    for key in ("YASEO_GOOGLE_ACCESS_TOKEN", "PSI_API_KEY", "CRUX_API_KEY", "GH_TOKEN", "GITHUB_TOKEN"):
        env.pop(key, None)
    env.update(DO_NOT_TRACK="1", DISABLE_TELEMETRY="1", NPM_CONFIG_IGNORE_SCRIPTS="true",
               NPM_CONFIG_AUDIT="false", NPM_CONFIG_FUND="false", CI="true")
    with tempfile.TemporaryDirectory(prefix="yaseo QA ") as temp:
        tmp = Path(temp)
        env.update(CODEX_HOME=str(tmp / "codex"), CLAUDE_CONFIG_DIR=str(tmp / "claude"),
                   XDG_CONFIG_HOME=str(tmp / "config"))
        test_codex_example(tmp, env)
        archive = build("v1.0.0", tmp / "release")
        checksum = (archive.parent / "SHA256SUMS.txt").read_text(encoding="ascii").split()[0]
        require(checksum == hashlib.sha256(archive.read_bytes()).hexdigest(), "Checksum mismatch")
        manual = tmp / "manual" / ".agents" / "skills"
        with ZipFile(archive) as source:
            source.extractall(manual)
        compare_folder(SKILLS, manual)
        verify_install(manual)
        test_demo(manual / "yaseo-gsc", tmp / "manual-output", env)
        test_uploads(archive.parent, tmp, env)
        for agent in AGENTS:
            install(tmp, f"{agent} project", [agent], "*", env)
        install(tmp, "combined project", list(AGENTS), "*", env)
        install(tmp, "single project", ["codex"], "yaseo-gsc", env)
    print("PASS | docs | bundle | Codex, Claude Code, Cursor individually and together | Search Console only")


if __name__ == "__main__":
    main()
