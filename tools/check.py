"""Verify the ten yaSEO bundles and run offline checks. Python 3.10+ and Node.js."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
NAMES = (
    "yaseo-gsc", "yaseo-analytics", "yaseo-technical", "yaseo-cwv",
    "yaseo-content", "yaseo-aeo-geo", "yaseo-gap", "yaseo-programmatic",
    "yaseo-local", "yaseo-international",
)
PYTHON = [sys.executable, "-B", "-X", "utf8"]
LICENSE_NAME = "yaSEO Community License 1.0"
LICENSE_FIELD = f"license: {LICENSE_NAME} (see LICENSE)"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_licenses():
    """Every standalone skill needs the same terms as the complete collection."""
    license_path = ROOT / "LICENSE"
    require(license_path.is_file(), "Missing repository LICENSE")
    terms = license_path.read_text(encoding="utf-8")
    require(terms.startswith(LICENSE_NAME + "\n") and
            "Copyright (c) 2026 Krystian Welcel" in terms and
            "5. Sale and paid access" in terms, "Unexpected repository LICENSE")
    for name in NAMES:
        folder = SKILLS / name
        copy = folder / "LICENSE"
        require(copy.is_file(), f"Missing {name}/LICENSE")
        require(copy.read_text(encoding="utf-8") == terms, f"License mismatch in {name}")
        doc = (folder / "SKILL.md").read_text(encoding="utf-8")
        require(LICENSE_FIELD in doc.split("\n---\n", 1)[0].splitlines(),
                f"Check the license field in {name}/SKILL.md")
    print("OK | repository LICENSE and 10 matching skill licenses", flush=True)


def verify_install(folder):
    """Compare only this collection. Other installed skills are left alone."""
    for name in NAMES:
        origin = SKILLS / name
        for source in origin.rglob("*"):
            if not source.is_file() or "__pycache__" in source.parts:
                continue
            copy = folder / name / source.relative_to(origin)
            require(copy.is_file(), f"Missing installed file {copy}")
            data = source.read_bytes().replace(b"\r\n", b"\n")
            require(copy.read_bytes().replace(b"\r\n", b"\n") == data, f"Changed file {copy}")
    print("All 10 installed skills match the source files.")


def validate(folder):
    for path in ("SKILL.md", "agents/openai.yaml", "assets/icon.svg", "scripts/audit.py"):
        require((folder / path).is_file(), f"Missing {folder.name}/{path}")
    doc = (folder / "SKILL.md").read_text(encoding="utf-8")
    top = doc.split("---\n", 2)
    require(len(top) == 3 and not top[0], f"Invalid front matter in {folder.name}")
    require(f"name: {folder.name}" in top[1].splitlines(), f"Name mismatch in {folder.name}")
    require(re.search(r"^description: \S", top[1], re.M), f"Missing description in {folder.name}")
    require(any((folder / "scripts").glob("test_*.py")), f"Missing tests in {folder.name}")
    for link in re.findall(r"\]\(((?:references|scripts|assets)/[^)#]+)", doc):
        require((folder / link).is_file(), f"Broken reference {folder.name}/{link}")


def smoke(folder, tmp, env):
    sample = folder / "references" / "example.json"
    if folder.name == "yaseo-cwv":
        guide = (folder / "references" / "data.md").read_text(encoding="utf-8")
        sample = tmp / "cwv.json"
        sample.write_text(guide.split("~~~json\n", 1)[1].split("\n~~~", 1)[0], encoding="utf-8")
    outputs = []
    for lang in ("en", "pl"):
        out = tmp / f"{folder.name}-{lang}"
        command = PYTHON + [folder / "scripts" / "audit.py", sample, "--lang", lang, "--out", out]
        subprocess.run(command, cwd=tmp, check=True, stdout=subprocess.DEVNULL, env=env)
        web = (out / "report.html").read_text(encoding="utf-8")
        md = (out / "report.md").read_text(encoding="utf-8")
        data = json.loads((out / "report.json").read_text(encoding="utf-8"))
        require(f'lang="{lang}"' in web and data["language"] == lang and md.strip(),
                f"Bad {lang} report from {folder.name}")
        outputs.append(md)
    require(outputs[0] != outputs[1], f"Identical EN and PL reports from {folder.name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--installed", type=Path, help="Compare a .agents/skills or .claude/skills directory")
    args = parser.parse_args()
    require(sys.version_info >= (3, 10), "Use Python 3.10 or later.")
    require({p.parent.name for p in SKILLS.rglob("SKILL.md")} == set(NAMES)
            and len(list(SKILLS.rglob("SKILL.md"))) == len(NAMES), "Unexpected skill list.")
    check_licenses()
    node = shutil.which("node")
    require(node, "Install Node.js to run the browser observer tests offline.")
    env = os.environ.copy()
    for key in ("YASEO_GOOGLE_ACCESS_TOKEN", "PSI_API_KEY", "CRUX_API_KEY"):
        env.pop(key, None)
    if args.installed:
        verify_install(args.installed.resolve())
    with tempfile.TemporaryDirectory(prefix="yaseo checks ") as td:
        tmp = Path(td)
        for name in NAMES:
            print(f"\n[{name}]", flush=True)
            folder = SKILLS / name
            validate(folder)
            # Each package ships its own scripts with the same module names.
            cmd = PYTHON + ["-m", "unittest", "discover", "-s", folder / "scripts", "-p", "test_*.py"]
            subprocess.run(cmd, check=True, cwd=tmp, env=env)
            smoke(folder, tmp, env)
        observer = SKILLS / "yaseo-cwv" / "scripts" / "test_observe.cjs"
        subprocess.run([node, "--test", observer], check=True, cwd=tmp, env=env)
    print("OK | 10 skills | Python and Node tests | 20 EN/PL report runs (HTML, Markdown, JSON)")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"Check failed: {error}")
