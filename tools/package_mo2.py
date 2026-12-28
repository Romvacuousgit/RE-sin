#!/usr/bin/env python3
"""Package gamedata/ into an MO2-ready zip under dist/."""

from __future__ import annotations

import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GAMEDATA = ROOT / "gamedata"
DIST = ROOT / "dist"
ARCHIVE_NAME = "sin_campaign_v0.1_MO2.zip"


def iter_package_files() -> list[Path]:
    files: list[Path] = []
    for path in sorted(GAMEDATA.rglob("*")):
        if path.is_file():
            files.append(path)
    readme = ROOT / "README.md"
    if readme.is_file():
        files.append(readme)
    return files


def main() -> int:
    if not GAMEDATA.is_dir():
        print("package_mo2.py: missing gamedata/ directory", file=sys.stderr)
        return 1

    DIST.mkdir(parents=True, exist_ok=True)
    archive_path = DIST / ARCHIVE_NAME
    if archive_path.exists():
        archive_path.unlink()

    files = iter_package_files()
    if not any(path.is_relative_to(GAMEDATA) for path in files):
        print("package_mo2.py: gamedata/ contains no files", file=sys.stderr)
        return 1

    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            if path.is_relative_to(GAMEDATA):
                arcname = path.relative_to(ROOT).as_posix()
            else:
                arcname = path.name
            archive.write(path, arcname)

    print(f"Wrote {archive_path.relative_to(ROOT).as_posix()}")
    print(f"  files: {len(files)}")
    print("  archive root: gamedata/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
