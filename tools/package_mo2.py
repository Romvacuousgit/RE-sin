#!/usr/bin/env python3
"""Package gamedata/ into an MO2-ready zip under dist/.

Packaging refuses to write an archive if the containment check fails.
"""

from __future__ import annotations

import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = Path(__file__).resolve().parent
GAMEDATA = ROOT / "gamedata"
DIST = ROOT / "dist"
ARCHIVE_NAME = "sin_campaign_v0.1_MO2.zip"

if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import check_skeleton  # noqa: E402


def iter_package_files() -> list[Path]:
    files: list[Path] = []
    for path in sorted(GAMEDATA.rglob("*")):
        if path.is_file():
            files.append(path)
    readme = ROOT / "README.md"
    if readme.is_file():
        files.append(readme)
    return files


def planned_archive_names(files: list[Path]) -> list[str]:
    names: list[str] = []
    for path in files:
        if path.is_relative_to(GAMEDATA):
            names.append(path.relative_to(ROOT).as_posix())
        else:
            names.append(path.name)
    return names


def main() -> int:
    if check_skeleton.main() != 0:
        print("package_mo2.py: containment check failed; refusing to package", file=sys.stderr)
        return 1

    if not GAMEDATA.is_dir():
        print("package_mo2.py: missing gamedata/ directory", file=sys.stderr)
        return 1

    files = iter_package_files()
    if not any(path.is_relative_to(GAMEDATA) for path in files):
        print("package_mo2.py: gamedata/ contains no files", file=sys.stderr)
        return 1

    member_errors: list[str] = []
    check_skeleton.check_package_members(planned_archive_names(files), member_errors)
    if member_errors:
        print("package_mo2.py: package layout check failed; refusing to package", file=sys.stderr)
        for item in member_errors:
            print(f"  - {item}", file=sys.stderr)
        return 1

    DIST.mkdir(parents=True, exist_ok=True)
    archive_path = DIST / ARCHIVE_NAME
    if archive_path.exists():
        archive_path.unlink()

    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            if path.is_relative_to(GAMEDATA):
                arcname = path.relative_to(ROOT).as_posix()
            else:
                arcname = path.name
            archive.write(path, arcname)

    with zipfile.ZipFile(archive_path, "r") as archive:
        written_errors: list[str] = []
        check_skeleton.check_package_members(archive.namelist(), written_errors)
        if written_errors:
            archive_path.unlink(missing_ok=True)
            print("package_mo2.py: written archive failed containment; removed it", file=sys.stderr)
            for item in written_errors:
                print(f"  - {item}", file=sys.stderr)
            return 1

    print(f"Wrote {archive_path.relative_to(ROOT).as_posix()}")
    print(f"  files: {len(files)}")
    print("  archive root: gamedata/")
    print("  containment check: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
