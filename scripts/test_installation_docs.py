#!/usr/bin/env python3
"""Tests of the manual copy and removal steps in docs/installation.md.

Usage:
    python -m unittest scripts.test_installation_docs -v

The Bash blocks are extracted from the document and run as written against
temporary directories, so the text a consumer sees is what is tested. Only the
path placeholders are replaced. PowerShell blocks are not run. No Claude Code,
no network. Standard library only.
"""

import hashlib
import os
import re
import shutil
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "installation.md"
SKILL = ".claude/skills/android-select-architecture"
AGENT = ".claude/agents/android-architect.md"
PARENTS = {".claude", ".claude/skills", ".claude/agents"}
TOOLKIT_PLACEHOLDER = "<path to android-agent-toolkit>"
APP_PLACEHOLDER = "<path to your Android app repository>"
REFUSAL = "Destination already exists"

COPY_SHAPE = (
    'TOOLKIT="%s"' % TOOLKIT_PLACEHOLDER,
    'APP="%s"' % APP_PLACEHOLDER,
    'SKILL_DST="$APP/%s"' % SKILL,
    'AGENT_DST="$APP/%s"' % AGENT,
    '[ -e "$SKILL_DST" ]', '[ -L "$SKILL_DST" ]',
    '[ -e "$AGENT_DST" ]', '[ -L "$AGENT_DST" ]',
    'cp -R "$TOOLKIT/%s" "$SKILL_DST"' % SKILL,
    'cp "$TOOLKIT/%s" "$AGENT_DST"' % AGENT,
    REFUSAL,
)
REMOVAL_SHAPE = (
    'APP="%s"' % APP_PLACEHOLDER,
    'rm -r "$APP/%s"' % SKILL,
    'rm "$APP/%s"' % AGENT,
)


class ShapeError(Exception):
    """The document no longer has the block this test expects."""


def bash_block(text, heading):
    """The only bash block under the level two heading given."""
    sections = re.findall(
        r"^## %s\n(.*?)(?=^## |\Z)" % re.escape(heading), text, re.M | re.S)
    if len(sections) != 1:
        raise ShapeError("expected one section %r, found %d"
                         % (heading, len(sections)))
    blocks = re.findall(r"^```bash\n(.*?)^```$", sections[0], re.M | re.S)
    if len(blocks) != 1:
        raise ShapeError("expected one bash block under %r, found %d"
                         % (heading, len(blocks)))
    return blocks[0]


def checked(block, shape, placeholders):
    for part in shape:
        if part not in block:
            raise ShapeError("block no longer contains %r" % part)
    for placeholder in placeholders:
        if block.count(placeholder) != 1:
            raise ShapeError("expected placeholder %r exactly once"
                             % placeholder)
    if sorted(re.findall(r"<[^>\n]*>", block)) != sorted(placeholders):
        raise ShapeError("unexpected placeholder in block")
    return block


def copy_block(text):
    return checked(bash_block(text, "Copy: Bash (macOS, Linux, Git Bash)"),
                   COPY_SHAPE, (TOOLKIT_PLACEHOLDER, APP_PLACEHOLDER))


def removal_block(text):
    block = checked(bash_block(text, "Removal"),
                    REMOVAL_SHAPE, (APP_PLACEHOLDER,))
    commands = [line for line in block.splitlines() if line.strip()]
    if len(commands) != len(REMOVAL_SHAPE):
        raise ShapeError("removal block has an unexpected command")
    return block


def snapshot(top):
    """{relative path: (type, mode, size, sha256 or link target)}."""
    found = {}
    for current, dirs, files in os.walk(str(top)):
        for name in dirs + files:
            path = Path(current, name)
            info = path.lstat()
            size = detail = None
            if path.is_symlink():
                detail = os.readlink(str(path))
            elif path.is_file():
                size = info.st_size
                detail = hashlib.sha256(path.read_bytes()).hexdigest()
            found[path.relative_to(top).as_posix()] = (
                stat.S_IFMT(info.st_mode), stat.S_IMODE(info.st_mode),
                size, detail)
    return found


def installed(path):
    return path in (SKILL, AGENT) or path.startswith(SKILL + "/")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class ShapeTests(unittest.TestCase):
    """A changed document fails with a message, not with a partial run."""

    def setUp(self):
        self.text = DOC.read_text(encoding="utf-8")

    def test_current_document_has_the_expected_blocks(self):
        copy_block(self.text)
        removal_block(self.text)

    def test_missing_heading_is_reported(self):
        with self.assertRaisesRegex(ShapeError, "expected one section"):
            copy_block(self.text.replace("## Copy: Bash", "## Other"))

    def test_wrong_block_language_is_reported(self):
        with self.assertRaisesRegex(ShapeError, "expected one bash block"):
            copy_block(self.text.replace("```bash", "```sh"))

    def test_changed_destination_is_reported(self):
        with self.assertRaisesRegex(ShapeError, "no longer contains"):
            copy_block(self.text.replace("$APP/" + AGENT, "$APP/other.md"))

    def test_extra_removal_command_is_reported(self):
        extra = self.text.replace('rm "$APP/%s"' % AGENT,
                                  'rm "$APP/%s"\nrm -r "$APP"' % AGENT)
        with self.assertRaisesRegex(ShapeError, "unexpected command"):
            removal_block(extra)

    def test_every_marketplace_remove_command_names_the_local_scope(self):
        lines = [line for line in self.text.splitlines()
                 if line.startswith("claude plugin marketplace remove")]
        self.assertTrue(lines)
        for line in lines:
            self.assertIn("--scope local", line)


@unittest.skipUnless(os.name == "posix" and shutil.which("bash"),
                     "needs a POSIX system with bash")
class ManualCopyTests(unittest.TestCase):

    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.base = Path(holder.name)
        self.home = self.base / "home"
        self.home.mkdir()
        self.toolkit = self.make_toolkit("toolkit")
        self.app = self.make_app("app")
        self.text = DOC.read_text(encoding="utf-8")

    def make_toolkit(self, name):
        top = self.base / name
        for relative in (SKILL, AGENT):
            source, target = ROOT / relative, top / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            if source.is_dir():
                shutil.copytree(str(source), str(target))
            else:
                shutil.copy2(str(source), str(target))
        write(top / ".claude" / "CLAUDE.md", "toolkit maintainer file\n")
        return top

    def make_app(self, name):
        top = self.base / name
        write(top / "settings.gradle.kts", 'rootProject.name = "Sample"\n')
        write(top / "app" / "build.gradle.kts", "plugins {}\n")
        return top

    def run_bash(self, script):
        return subprocess.run(
            [shutil.which("bash"), "--noprofile", "--norc", "-c", script],
            cwd=str(self.base), stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            timeout=30, env={"PATH": os.environ["PATH"],
                             "HOME": str(self.home), "LC_ALL": "C"})

    def copy(self, toolkit=None, app=None):
        block = copy_block(self.text)
        block = block.replace(TOOLKIT_PLACEHOLDER, str(toolkit or self.toolkit))
        return self.run_bash(
            block.replace(APP_PLACEHOLDER, str(app or self.app)))

    def remove(self, app=None):
        return self.run_bash(removal_block(self.text).replace(
            APP_PLACEHOLDER, str(app or self.app)))

    def assert_installed(self, before, toolkit=None, app=None):
        """Assets equal the source, and nothing else in the app changed."""
        toolkit, app = toolkit or self.toolkit, app or self.app
        after = snapshot(app)
        assets = lambda found: {p: v for p, v in found.items() if installed(p)}
        self.assertEqual(assets(after), assets(snapshot(toolkit)))
        others = {p: v for p, v in after.items()
                  if not installed(p) and not (p in PARENTS and p not in before)}
        self.assertEqual(others, before)

    def assert_round_trip(self):
        before = snapshot(self.app)
        result = self.copy()
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        self.assert_installed(before)
        result = self.remove()
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        after = snapshot(self.app)
        self.assertEqual(
            {p: v for p, v in after.items() if p in before}, before)
        self.assertLessEqual(set(after) - set(before), PARENTS)

    def assert_refused(self):
        before = snapshot(self.base)
        result = self.copy()
        self.assertIn(REFUSAL, result.stderr)
        self.assertEqual(snapshot(self.base), before)

    def test_clean_consumer(self):
        self.assert_round_trip()

    def test_existing_claude_md_files(self):
        write(self.app / "CLAUDE.md", "# App\nOwn guidance.\n")
        write(self.app / ".claude" / "CLAUDE.md", "# More own guidance\n")
        self.assert_round_trip()

    def test_existing_settings(self):
        write(self.app / ".claude" / "settings.json", '{"model": "x"}\n')
        write(self.app / ".claude" / "settings.local.json",
              '{"enabledPlugins": {"other@other": false}}\n')
        self.assert_round_trip()

    def test_removal_keeps_sibling_skill_and_agent(self):
        write(self.app / ".claude/skills/own-skill/SKILL.md", "own\n")
        write(self.app / ".claude/skills/android-select-architecture-2/SKILL.md",
              "similar name\n")
        write(self.app / ".claude/agents/own-agent.md", "own\n")
        self.assert_round_trip()

    def test_second_copy_refuses(self):
        self.assertEqual(self.copy().returncode, 0)
        self.assert_refused()

    def test_only_skill_destination_exists(self):
        write(self.app / SKILL / "SKILL.md", "own\n")
        self.assert_refused()

    def test_only_agent_destination_exists(self):
        write(self.app / AGENT, "own\n")
        self.assert_refused()

    def test_dangling_link_at_skill_destination(self):
        path = self.app / SKILL
        path.parent.mkdir(parents=True)
        path.symlink_to(self.base / "elsewhere-skill")
        self.assert_refused()

    def test_dangling_link_at_agent_destination(self):
        path = self.app / AGENT
        path.parent.mkdir(parents=True)
        path.symlink_to(self.base / "elsewhere-agent.md")
        self.assert_refused()

    def test_live_link_at_agent_destination(self):
        write(self.base / "shared.md", "shared\n")
        path = self.app / AGENT
        path.parent.mkdir(parents=True)
        path.symlink_to(self.base / "shared.md")
        self.assert_refused()

    def test_paths_containing_spaces(self):
        self.toolkit = self.make_toolkit("tool kit clone")
        self.app = self.make_app("my android app")
        self.assert_round_trip()

    def test_upgrade_by_removal_then_copy_leaves_no_stale_file(self):
        newer = self.make_toolkit("newer")
        write(self.toolkit / SKILL / "references" / "dropped.md", "old\n")
        write(newer / SKILL / "SKILL.md", "newer skill\n")
        write(newer / AGENT, "newer agent\n")
        before = snapshot(self.app)
        self.assertEqual(self.copy().returncode, 0)
        self.assertTrue((self.app / SKILL / "references/dropped.md").exists())
        self.assertEqual(self.remove().returncode, 0)
        self.assertEqual(self.copy(toolkit=newer).returncode, 0)
        self.assert_installed(before, toolkit=newer)

    def test_removal_does_not_use_an_inherited_or_unset_app(self):
        # The block runs in a new shell, so it must set APP itself.
        first = removal_block(self.text).lstrip().splitlines()[0]
        self.assertTrue(first.startswith("APP="), first)


if __name__ == "__main__":
    unittest.main()
