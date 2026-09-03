r"""Compile the Windows installer from the bundle spwb.spec produced.

    python tools/build_installer.py

The version is read from the application rather than typed into the .iss, so
the installer, the About box and the wheel cannot disagree about what this
is. Somebody has to keep those together, and a person editing three files is
the one part of that which is certain to drift.

Needs Inno Setup 6. A GitHub Windows runner has it already; locally,
``winget install JRSoftware.InnoSetup`` puts it under LOCALAPPDATA rather
than in Program Files, so both are looked for.

The installer wraps the same directory the zip does - see spwb.spec for why
that is a directory and not a one-file executable.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

SCRIPT = ROOT / "installer" / "spwb.iss"
BUNDLE = ROOT / "dist" / "SPWB"
DIST = ROOT / "dist"
TIMEOUT_SECONDS = 900.0
SELFTEST_TIMEOUT_SECONDS = 300.0

#: winget and the traditional installer put ISCC in different places
COMPILER_CANDIDATES = (
    Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Inno Setup 6" / "ISCC.exe",
    Path(os.environ.get("ProgramFiles(x86)", "")) / "Inno Setup 6" / "ISCC.exe",
    Path(os.environ.get("ProgramFiles", "")) / "Inno Setup 6" / "ISCC.exe",
)


def find_compiler() -> Path | None:
    for candidate in COMPILER_CANDIDATES:
        if candidate.name and candidate.is_file():
            return candidate
    return None


def bundle_version() -> str:
    """Ask the built application what version it is.

    Not a formality. dist/SPWB survives a version bump in the source tree,
    so without this the installer takes its name and its VersionInfo from
    app_config while carrying whatever was built last - which is precisely
    the drift this script exists to prevent, arriving by the back door.
    The bundle's own --selftest already prints the version, so nothing new
    has to be maintained to ask it.
    """
    with tempfile.TemporaryDirectory() as tmp:
        report = Path(tmp) / "selftest.txt"
        subprocess.run([str(BUNDLE / "SPWB.exe"), "--selftest", str(report)],
                       timeout=SELFTEST_TIMEOUT_SECONDS, check=False)
        if not report.is_file():
            raise RuntimeError(
                f"{BUNDLE / 'SPWB.exe'} wrote no self-test report, so the "
                "bundle cannot be identified or trusted.")
        first = report.read_text(encoding="utf8").splitlines()[0]

    # "SPWB 1.1.0 self-test"
    parts = first.split()
    if len(parts) < 2:
        raise RuntimeError(f"Unexpected self-test header: {first!r}")
    return parts[1]


def main() -> int:
    if sys.platform != "win32":
        print("The installer is Windows-only. macOS ships the .app in a zip,"
              " and Linux installs from PyPI.", file=sys.stderr)
        return 1

    if not BUNDLE.is_dir():
        print(f"No bundle at {BUNDLE}.\n\nBuild it first:\n\n"
              "    python -m PyInstaller spwb.spec --noconfirm\n\n"
              "or run tools/build_standalone.py, which also self-tests it.",
              file=sys.stderr)
        return 1

    compiler = find_compiler()
    if compiler is None:
        print("Inno Setup 6 was not found. Looked in:", file=sys.stderr)
        for candidate in COMPILER_CANDIDATES:
            print(f"  {candidate}", file=sys.stderr)
        print("\nInstall it with:  winget install JRSoftware.InnoSetup",
              file=sys.stderr)
        return 1

    # app_config is Qt-free by contract, which is what makes it readable from
    # a packaging script that must not drag PySide6 in to learn a version.
    from spwb import app_config

    version = app_config.APP_VERSION

    bundled = bundle_version()
    if bundled != version:
        print(f"""\
The bundle in {BUNDLE} reports version {bundled}, but this source tree is
{version}.

Compiling now would produce SPWBSetup-{version}.exe carrying {bundled}: an
installer whose file name, Add or Remove Programs entry and About box all
disagree with each other.

Rebuild the bundle first:

    python -m PyInstaller spwb.spec --noconfirm
""", file=sys.stderr)
        return 1

    command = [str(compiler), f"/DAppVersion={version}", str(SCRIPT)]
    print(f"$ {subprocess.list2cmdline(command)}\n")

    completed = subprocess.run(command, cwd=ROOT, timeout=TIMEOUT_SECONDS)
    if completed.returncode != 0:
        print(f"\nInno Setup failed with code {completed.returncode}.",
              file=sys.stderr)
        return completed.returncode

    installer = DIST / f"SPWBSetup-{version}.exe"
    if not installer.is_file():
        print(f"\nInno Setup reported success but {installer} is not there.",
              file=sys.stderr)
        return 1

    print(f"\nInstaller: {installer}")
    print(f"Size     : {installer.stat().st_size / 1_000_000:.0f} MB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
