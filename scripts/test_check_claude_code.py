"""Tests for check_claude_code.py. Standard library only.

Run from the repository root:
    python scripts/test_check_claude_code.py
"""

from __future__ import annotations

import io
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_claude_code as cc  # noqa: E402


def completed(stdout="", returncode=0, stderr=""):
    return subprocess.CompletedProcess(
        args=["claude", "--version"], returncode=returncode,
        stdout=stdout, stderr=stderr)


def run_main(argv=()):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        try:
            code = cc.main(list(argv))
        except SystemExit as exc:  # argparse exits with 2
            code = exc.code
    return code, out.getvalue(), err.getvalue()


class ParseVersionTests(unittest.TestCase):
    def test_accepts_claude_code_suffix(self):
        self.assertEqual(cc.parse_version("2.1.332 (Claude Code)"), "2.1.332")

    def test_accepts_bare_version_with_newline(self):
        self.assertEqual(cc.parse_version("2.1.332\n"), "2.1.332")

    def test_rejects_text_without_version(self):
        self.assertIsNone(cc.parse_version("command not found"))

    def test_rejects_partial_version(self):
        self.assertIsNone(cc.parse_version("2.1"))

    def test_keeps_prerelease(self):
        self.assertEqual(cc.parse_version("2.1.332-beta.1"), "2.1.332-beta.1")
        self.assertEqual(
            cc.parse_version("2.1.332-beta.1 (Claude Code)\n"), "2.1.332-beta.1")

    def test_rejects_four_part_version(self):
        self.assertIsNone(cc.parse_version("2.1.332.4"))
        self.assertIsNone(cc.parse_version("2.1.332.4 (Claude Code)"))


class CheckTests(unittest.TestCase):
    def test_missing_executable_exits_3(self):
        with mock.patch.object(cc.shutil, "which", return_value=None):
            code, out, err = run_main()
        self.assertEqual(code, 3)
        self.assertIn("not found", out + err)

    def test_tested_version_exits_0(self):
        with mock.patch.object(cc.shutil, "which", return_value="/x/claude"), \
                mock.patch.object(cc.subprocess, "run",
                                  return_value=completed("2.1.332 (Claude Code)\n")):
            code, out, _ = run_main()
        self.assertEqual(code, 0)
        self.assertIn("2.1.332", out)
        self.assertIn("tested", out)

    def test_untested_version_exits_1_and_names_both_versions(self):
        with mock.patch.object(cc.shutil, "which", return_value="/x/claude"), \
                mock.patch.object(cc.subprocess, "run",
                                  return_value=completed("2.2.0 (Claude Code)\n")):
            code, out, _ = run_main()
        self.assertEqual(code, 1)
        self.assertIn("2.2.0", out)
        self.assertIn("2.1.332", out)

    def test_unparseable_output_exits_3(self):
        with mock.patch.object(cc.shutil, "which", return_value="/x/claude"), \
                mock.patch.object(cc.subprocess, "run",
                                  return_value=completed("hello\n")):
            code, _, _ = run_main()
        self.assertEqual(code, 3)

    def _main_with_output(self, text):
        with mock.patch.object(cc.shutil, "which", return_value="/x/claude"), \
                mock.patch.object(cc.subprocess, "run",
                                  return_value=completed(text)):
            return run_main()

    def test_prerelease_is_untested_and_printed_with_suffix(self):
        for text in ("2.1.332-beta.1", "2.1.332-beta.1 (Claude Code)\n"):
            code, out, _ = self._main_with_output(text)
            self.assertEqual(code, 1, text)
            self.assertIn("2.1.332-beta.1", out)

    def test_malformed_output_exits_3(self):
        for text in ("2.1.332.4", "2.1.332.4 (Claude Code)",
                     "2.1.332 (Claude Code) extra", "v2.1.332"):
            code, _, _ = self._main_with_output(text)
            self.assertEqual(code, 3, text)

    def test_existing_outputs_still_classified(self):
        for text, expected in (("2.1.332 (Claude Code)\n", 0), ("2.1.332\n", 0),
                               ("2.2.0 (Claude Code)", 1), ("hello", 3),
                               ("2.1", 3)):
            code, _, _ = self._main_with_output(text)
            self.assertEqual(code, expected, text)

    def test_nonzero_exit_exits_3(self):
        with mock.patch.object(cc.shutil, "which", return_value="/x/claude"), \
                mock.patch.object(cc.subprocess, "run",
                                  return_value=completed("2.1.332\n", returncode=1)):
            code, _, _ = run_main()
        self.assertEqual(code, 3)

    def test_timeout_exits_3(self):
        exc = subprocess.TimeoutExpired(cmd="claude", timeout=15)
        with mock.patch.object(cc.shutil, "which", return_value="/x/claude"), \
                mock.patch.object(cc.subprocess, "run", side_effect=exc):
            code, _, _ = run_main()
        self.assertEqual(code, 3)

    def test_oserror_exits_3(self):
        with mock.patch.object(cc.shutil, "which", return_value="/x/claude"), \
                mock.patch.object(cc.subprocess, "run", side_effect=OSError("boom")):
            code, _, _ = run_main()
        self.assertEqual(code, 3)

    def test_undecodable_output_exits_3(self):
        exc = UnicodeDecodeError("utf-8", b"\xff", 0, 1, "invalid start byte")
        with mock.patch.object(cc.shutil, "which", return_value="/x/claude"), \
                mock.patch.object(cc.subprocess, "run", side_effect=exc):
            code, out, err = run_main()
        self.assertEqual(code, 3)
        self.assertIn("decode", out + err)

    def test_usage_error_exits_2(self):
        code, _, _ = run_main(["--no-such-flag"])
        self.assertEqual(code, 2)

    def test_run_has_no_shell_and_a_timeout(self):
        with mock.patch.object(cc.shutil, "which", return_value="/x/claude"), \
                mock.patch.object(cc.subprocess, "run",
                                  return_value=completed("2.1.332\n")) as run:
            run_main()
        args, kwargs = run.call_args
        self.assertEqual(args[0], ["/x/claude", "--version"])
        self.assertFalse(kwargs.get("shell", False))
        self.assertIsNotNone(kwargs.get("timeout"))


if __name__ == "__main__":
    unittest.main()
