"""Build the project bundle and one upload per Claude.ai skill (Python 3.10+)."""
import argparse
import hashlib
from pathlib import Path, PurePosixPath
import re
import subprocess
from zipfile import ZIP_STORED, ZipFile, ZipInfo

from check import NAMES, ROOT, check_licenses, require


def tracked_files():
    """Only package regular files under the ten recognized skill directories."""
    result = subprocess.check_output(
        ["git", "ls-files", "-s", "-z", "--", "skills/"], cwd=ROOT
    ).decode("utf-8")
    files = {}
    for entry in result.split("\0"):
        if not entry:
            continue
        meta, name = entry.split("\t", 1)
        mode, _, stage = meta.split()
        path = PurePosixPath(name)
        require(mode == "100644" and stage == "0", f"Unexpected Git entry {name}")
        require(len(path.parts) >= 3 and path.parts[1] in NAMES, f"Unexpected file {name}")
        relative = path.relative_to("skills")
        require(all(re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", s) for s in relative.parts),
                f"Unsafe package path {relative}")
        source = ROOT / path
        require(source.is_file() and not source.is_symlink() and
                source.resolve().is_relative_to((ROOT / "skills").resolve()), f"Check {name}")
        files[relative.as_posix()] = source
    require(len({p.casefold() for p in files}) == len(files), "Case-insensitive path collision")
    for name in NAMES:
        for item in ("SKILL.md", "LICENSE", "scripts/audit.py", "agents/openai.yaml", "assets/icon.svg"):
            require(f"{name}/{item}" in files, f"Missing {name}/{item} in Git")
    return files


def write_zip(archive, files):
    # Fixed timestamps and stored entries keep the same bytes across platforms.
    with ZipFile(archive, "x", compression=ZIP_STORED) as target:
        for name, path in sorted(files.items()):
            info = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            target.writestr(info, path.read_bytes())
    with ZipFile(archive) as check:
        require(check.testzip() is None and check.namelist() == sorted(files), "ZIP validation failed")
        for name, path in files.items():
            require(check.read(name) == path.read_bytes(), f"Changed package file {name}")
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    print(f"{archive.name} | {len(files)} files | SHA-256 {digest}")
    return f"{digest}  {archive.name}\n"


def build(version, output):
    require(re.fullmatch(r"v\d+\.\d+\.\d+", version), "Expected vMAJOR.MINOR.PATCH")
    check_licenses()
    files = tracked_files()
    output.mkdir(parents=True, exist_ok=True)
    archive = output / f"yaseo-skills-{version}.zip"
    checksums = output / "SHA256SUMS.txt"
    individual = output / "SHA256SUMS-claude-ai.txt"
    uploads = {name: output / f"{name}.zip" for name in sorted(NAMES)}
    for path in (archive, checksums, individual, *uploads.values()):
        require(not path.exists(), f"{path.name} already exists. Use a fresh output directory.")
    # Keep the original bundle and checksum stable when adding release assets.
    with checksums.open("x", encoding="ascii", newline="\n") as out:
        out.write(write_zip(archive, files))
    with individual.open("x", encoding="ascii", newline="\n") as out:
        for name, destination in uploads.items():
            contents = {key: path for key, path in files.items() if key.startswith(f"{name}/")}
            out.write(write_zip(destination, contents))
    return archive


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", help="e.g. v1.0.0")
    parser.add_argument("--out", type=Path, required=True, help="New folder for ZIP and SHA256SUMS.txt")
    args = parser.parse_args()
    build(args.version, args.out)
