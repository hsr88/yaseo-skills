"""Exercise the actual installer, ZIP layout, single-skill demo and docs."""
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
from check import NAMES, PYTHON, ROOT, SKILLS, require, verify_install

CLI = "skills@1.12.2"


def test_docs():
    for path in [ROOT / "README.md", ROOT / "README.pl.md", ROOT / "CHANGELOG.md",
                 *sorted((ROOT / "docs").rglob("*.md"))]:
        body = path.read_text(encoding="utf-8")
        for link in re.findall(r"\]\(([^)]+)\)", body):
            if link.startswith(("https://", "#")):
                continue
            target = (path.parent / link.split("#", 1)[0]).resolve()
            require(target.is_relative_to(ROOT) and target.is_file(), f"Broken link {path} -> {link}")
    for lang in ("en", "pl"):
        asset = ROOT / "docs" / "assets" / f"gsc-{lang}.png"
        require(asset.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"), f"Invalid screenshot {asset}")
    require((ROOT / "docs/assets/yaseo-skills.webp").read_bytes()[8:12] == b"WEBP", "Invalid banner")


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


def install(tmp, target, skill, env):
    project = tmp / target
    subprocess.run(["git", "init", "-q", str(project)], check=True, env=env)
    npx = shutil.which("npx.cmd" if os.name == "nt" else "npx")
    require(npx, "Install Node.js with npm first")
    subprocess.run([npx, "--yes", CLI, "add", str(ROOT), "--agent", "codex", "--skill", skill, "--yes"],
                   check=True, cwd=project, env=env, timeout=120)
    installed = project / ".agents" / "skills"
    actual = {file.parent.name for file in installed.glob("*/SKILL.md")}
    require(actual == (set(NAMES) if skill == "*" else {skill}), f"Unexpected installation {actual}")
    return installed


def compare_folder(source, target):
    def collect(path):
        return {p.relative_to(path): p.read_bytes() for p in path.rglob("*")
                if p.is_file() and "__pycache__" not in p.parts}
    require(collect(source) == collect(target), f"File mismatch in {target}")


def main():
    test_docs()
    env = os.environ.copy()
    for key in ("YASEO_GOOGLE_ACCESS_TOKEN", "PSI_API_KEY", "CRUX_API_KEY", "GH_TOKEN", "GITHUB_TOKEN"):
        env.pop(key, None)
    env.update(DO_NOT_TRACK="1", DISABLE_TELEMETRY="1", NPM_CONFIG_IGNORE_SCRIPTS="true",
               NPM_CONFIG_AUDIT="false", NPM_CONFIG_FUND="false", CI="true")
    with tempfile.TemporaryDirectory(prefix="yaseo QA ") as temp:
        tmp = Path(temp)
        env.update(CODEX_HOME=str(tmp / "codex"), XDG_CONFIG_HOME=str(tmp / "config"))
        archive = build("v1.0.0", tmp / "release")
        checksum = (archive.parent / "SHA256SUMS.txt").read_text(encoding="ascii").split()[0]
        require(checksum == hashlib.sha256(archive.read_bytes()).hexdigest(), "Checksum mismatch")
        manual = tmp / "manual" / ".agents" / "skills"
        with ZipFile(archive) as source:
            source.extractall(manual)
        compare_folder(SKILLS, manual)
        verify_install(manual)
        test_demo(manual / "yaseo-gsc", tmp / "manual-output", env)
        full = install(tmp, "full project", "*", env)
        verify_install(full)
        single = install(tmp, "single project", "yaseo-gsc", env)
        compare_folder(SKILLS / "yaseo-gsc", single / "yaseo-gsc")
        test_demo(single / "yaseo-gsc", tmp / "single-output", env)
    print("PASS | docs | ZIP + checksum | 10 skills | Search Console only | EN and PL demo")


if __name__ == "__main__":
    main()
