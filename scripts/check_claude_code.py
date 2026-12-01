#!/usr/bin/env python3
"""Report whether the installed Claude Code version is one this toolkit tested.

Usage:
    python scripts/check_claude_code.py

This is an optional helper. It needs no network and no configuration, and the
validator does not call it. It only runs `claude --version`.

Exit codes:
    0  the installed version is a tested version
    1  the installed version is not a tested version
    2  usage error
    3  environment problem (executable missing, run failed, odd output)
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys

# Versions whose behaviour is recorded in docs/compatibility.md.
TESTED_VERSIONS = ("2.1.332",)

VERSION_RE = re.compile(
    r"\s*(\d+\.\d+\.\d+(?:-[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?"
    r"(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?)"
    r"(?:\s+\(Claude Code\))?\s*")
TIMEOUT_SECONDS = 15


def parse_version(text):
    """Return the version token from the whole of `text`, or None.

    The entire output must match: a semver-style core (X.Y.Z) with an optional
    prerelease and build suffix, then an optional "(Claude Code)" label. The
    token is returned with any suffix kept, so a prerelease never equals a
    tested release. Any other text, such as a fourth number or a leading "v",
    gives None.
    """
    match = VERSION_RE.fullmatch(text or "")
    if not match:
        return None
    return match.group(1)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Check the installed Claude Code version against the "
                    "versions this toolkit has been tested with.")
    parser.parse_args(argv)

    path = shutil.which("claude")
    if path is None:
        print("claude executable not found on PATH")
        return 3

    try:
        result = subprocess.run(
            [path, "--version"], capture_output=True, text=True,
            timeout=TIMEOUT_SECONDS, check=False)
    except subprocess.TimeoutExpired:
        print(f"claude --version timed out after {TIMEOUT_SECONDS} seconds")
        return 3
    except OSError as exc:
        print(f"could not run claude: {exc}")
        return 3
    except UnicodeError as exc:
        print(f"could not decode the output of claude --version: {exc}")
        return 3

    if result.returncode != 0:
        print(f"claude --version exited with status {result.returncode}")
        return 3

    version = parse_version(result.stdout)
    if version is None:
        print("could not read a version from the output of claude --version")
        return 3

    tested = ", ".join(TESTED_VERSIONS)
    if version in TESTED_VERSIONS:
        print(f"Claude Code {version}: tested version")
        return 0
    print(f"Claude Code {version}: untested version (tested: {tested})")
    return 1


if __name__ == "__main__":
    sys.exit(main())
