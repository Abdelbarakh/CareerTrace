"""Build the CareerTrace loopback launcher for the *current* desktop OS.

Install the optional build dependency first: python -m pip install pyinstaller
Run this script from any directory. Cross-compilation is not supported.
"""
from __future__ import annotations

from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build" / "desktop"


def main() -> int:
    command = [
        sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean",
        "--onedir", "--name", "CareerTrace",
        "--distpath", str(OUT / "dist"), "--workpath", str(OUT / "work"),
        "--specpath", str(OUT / "spec"), "--add-data", f"{ROOT / 'docs'}:docs",
        "--collect-data", "tzdata", str(ROOT / "careertrace.py")
    ]
    if sys.platform == "win32":
        command[-1:-1] = ["--icon", str(ROOT / "docs" / "assets" / "desktop.ico")]
    return subprocess.call(command, cwd=ROOT)


if __name__ == "__main__":
    raise SystemExit(main())
