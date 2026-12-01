# Repository boundaries verification record

Date: 1 December 2026
Scope: the boundary audit in `scripts/validate_toolkit.py` (F01.02):
file-set selection, private path rejection, secret scan, distributable asset
check, and the boundaries document.

**Evidence level: structurally valid only.** The validator and its unit tests
were run. No Claude Code session discovered or invoked anything, and no
Android project was built.

## Latest full run: c9ea87b (Python 3.11 minimum)

The supported Python minimum is now 3.11. This change touched docs and
docstrings only; no code path changed.

| Item | Value |
|---|---|
| Date and time | 1 December 2026, 05:59 IST |
| Operating system | Linux |
| Git | 2.47.3 |
| Branch | `feat/epic-1-python-3.11` |
| Pythons | 3.13.5 and 3.11.18 |

| Check | Command | Exit | Result |
|---|---|---|---|
| Full suite, Python 3.13.5 and 3.11.18 | `python3 -m unittest discover -s scripts -p 'test_*.py'` | 0 | Ran 155 tests, OK |
| Validator, Python 3.13.5 and 3.11.18 | `python3 scripts/validate_toolkit.py` | 0 | `file set: git`, 0 warnings |

Older interpreters are no longer supported, so no Python 3.8 run is planned.

Not run: native Windows, continuous integration, and a live Claude Code
session. Evidence level: structurally valid only.

## Earlier run at 243bb51 (155 tests, kept as history)

This was the latest result before the Python 3.11 minimum change above. It was run after the second architect re-review and two more automated review passes.

| Item | Value |
|---|---|
| Date and time | 1 December 2026, 05:52 IST |
| Operating system | Linux |
| Git | 2.47.3 |
| Pythons | 3.13.5 and 3.11.18 |

| Check | Command | Exit | Result |
|---|---|---|---|
| Full suite, Python 3.13.5 | `python3 -m unittest discover -s scripts -p 'test_*.py'` | 0 | Ran 155 tests, OK |
| Full suite, Python 3.11.18 | same command with a Python 3.11 interpreter | 0 | Ran 155 tests, OK |
| Validator, Python 3.13.5 | `python3 scripts/validate_toolkit.py` | 0 | `file set: git`, 0 warnings |
| Validator, Python 3.11.18 | same command with a Python 3.11 interpreter | 0 | `file set: git`, 0 warnings |

A first full run at abff41b (05:51 IST) failed 2 tests on both Pythons:
`test_staged_blob_read_is_offline_and_unreplaced` and
`test_unsupported_git_read_options_fail_closed_in_a_checkout`. The tests counted
the new rev-parse location checks as object reads. Commit 243bb51 fixed the test
filters only, and the suite was then run again.

### Changes since 8db64aa

These changes came from a second architect re-review and two more automated
review passes.

- A confirmed git checkout fails closed (nonzero exit) instead of falling back
  to tree mode when git is unavailable, cannot inspect it, lacks the safe read
  options, or cannot list the index, and when inherited variables point git at
  a different git dir or index.
- Tree mode is used only for directories without a `.git` entry, such as
  exported archives.
- A `.git` entry that is a symlink or junction is rejected before git runs.
- Git is launched from a resolved absolute path that is not inside the audited
  root or the current directory.
- Git pathnames keep their bytes.
- Working-copy reads check real path components for links.
- Markdown link checks skip destinations beneath reported links and report
  unreadable ones.
- Links under nested `.git` directories are reported.
- An unlistable skills directory is reported instead of crashing.
- Quoted placeholders must end at the closing quote.

Checkout validation needs git 2.45 or newer.

Not run for this entry: Python 3.8, Windows, continuous integration, and a live
Claude Code session. Evidence level: structurally valid only.

## Earlier run at 8db64aa (133 tests, kept as history)

This run was made before the latest run above. It was run after the fourth review pass listed below.

| Item | Value |
|---|---|
| Date and time | 1 December 2026, 04:16 IST |
| Operating system | Linux |
| Git | 2.47.3 |
| Tested commit | `8db64aa` on `feat/epic-1-foundation` |
| Pythons | 3.13.5 and 3.11.18 |

| Check | Command | Exit | Result |
|---|---|---|---|
| Full suite, Python 3.13.5 | `python3 -m unittest discover -s scripts -p 'test_*.py'` | 0 | Ran 133 tests, OK |
| Full suite, Python 3.11.18 | same command with a Python 3.11 interpreter | 0 | Ran 133 tests, OK |
| Validator, Python 3.13.5 | `python3 scripts/validate_toolkit.py` | 0 | `file set: git`, 0 warnings |
| Validator, Python 3.11.18 | same command with a Python 3.11 interpreter | 0 | `file set: git`, 0 warnings |

### Changes since 22cd8fe

These changes came from a fourth automated review pass.

- Quoted credentials are matched by their opening delimiter, so a value may
  contain the other quote character.
- Git paths are read as bytes and decoded with `os.fsdecode`.
- A submodule occupying a skill directory is reported once and is not walked.
- Windows directory junctions are treated as links. This is covered by mocked
  tests only, with no real Windows run.
- Conflict fixtures force a real merge.
- Direct validate calls in tests run with a scrubbed git environment.

Not run for this entry: Python 3.8, Windows, continuous integration, and a live
Claude Code session. Evidence level: structurally valid only.

## Earlier run at 22cd8fe (122 tests, kept as history)

| Item | Value |
|---|---|
| Date and time | 1 December 2026, 03:19 IST |
| Operating system | Linux |
| Git | 2.47.3 |
| Tested commit | `22cd8fe` on `feat/epic-1-foundation` |
| Pythons | 3.13.5 and 3.11.18 |

| Check | Command | Exit | Result |
|---|---|---|---|
| Full suite, Python 3.13.5 | `python3 -m unittest discover -s scripts -p 'test_*.py'` | 0 | Ran 122 tests, OK |
| Full suite, Python 3.11.18 | same command with a Python 3.11 interpreter | 0 | Ran 122 tests, OK |
| Validator, Python 3.13.5 | `python3 scripts/validate_toolkit.py` | 0 | `file set: git`, 0 warnings |
| Validator, Python 3.11.18 | same command with a Python 3.11 interpreter | 0 | `file set: git`, 0 warnings |
| Targeted run with `GIT_DEFAULT_HASH=sha256` set | `cd scripts && GIT_DEFAULT_HASH=sha256 python3 -m unittest -k gitlink -k unreadable_index_blob test_validate_toolkit` | 0 | Ran 5 tests, OK (test_git_index_gitlink_entry_rejected, test_git_mode_fails_on_unreadable_index_blob, test_gitlink_directory_on_disk_is_not_descended_or_read, test_gitlink_under_a_skill_is_not_enumerated_as_distributable, test_link_inside_a_checked_out_gitlink_is_not_walked) |

The fixtures pin `--object-format=sha1`, so this run shows only that the
fixtures are unaffected by `GIT_DEFAULT_HASH`. It is not SHA-256 coverage.

### Changes since b838e97

These changes came from a second review and three automated review passes.
Each fix added regression tests. Most were seen failing before the fix. A few
test-helper changes could not be.

- The symlink check covers every parent component before any working-copy read.
  The staged blob is still scanned.
- Distribution rules apply to index paths as well as files on disk.
- Secret occurrences are counted per source. Staged and working-copy
  occurrences are reconciled by rule and fingerprint, so one allowlist entry
  covers exactly one occurrence.
- Git reads run with `--no-lazy-fetch` and `--no-replace-objects`. The
  and the validator falls back to tree mode when git does not support them.
- Publishable files or directories that cannot be read, and non-regular files
  such as FIFOs, fail the audit.
- Submodule (gitlink) directories are not walked.
- Tree mode audits cache directories.
- Unrecognized frontmatter keys are fingerprinted, never printed.
- Placeholder exemptions match whole placeholder forms, not prefixes.
- Test fixtures are isolated from inherited `GIT_*` variables and are built
  from an explicit manifest.

Not run for this entry: Python 3.8, Windows, continuous integration, and a live
Claude Code session. Evidence level: structurally valid only.

## Earlier run at b838e97 (93 tests, kept as history)

| Item | Value |
|---|---|
| Date and time | 1 December 2026, 02:33 IST |
| Operating system | Linux |
| Tested commit | `b838e97` on `feat/epic-1-foundation` |
| Pythons | 3.13.5 and 3.11.18 |

| Check | Command | Exit | Result |
|---|---|---|---|
| Full suite, Python 3.13.5 | `python3 -m unittest discover -s scripts -p 'test_*.py'` | 0 | Ran 93 tests, OK |
| Full suite, Python 3.11.18 | same command with a Python 3.11 interpreter | 0 | Ran 93 tests, OK |
| Validator, Python 3.13.5 | `python3 scripts/validate_toolkit.py` | 0 | `file set: git`, 0 warnings |
| Validator, Python 3.11.18 | same command with a Python 3.11 interpreter | 0 | `file set: git`, 0 warnings |

### Review fixes since 182784c

Each fix added regression tests. Each of those tests failed before its fix.

- The secret scan reads staged blobs from the git index, plus working copies
  and untracked unignored files. It fails on unmerged or unreadable index
  entries.
- Symlinks and gitlinks are rejected and are never followed.
- Diagnostics no longer print link destinations or frontmatter values.
- The distributable set is only `templates/consumer-claude-guidance.md`, plus
  skill directories (every entry, including `__pycache__`) and agent files.
- The allowlist applies only to secret rules. It needs a non-blank string
  reason, and each entry is used once.
- The assignment heuristic matches credential field names, optionally prefixed
  with `_`, `.` or `-` segments. It supports unquoted values and needs matching
  quotes.

## Earlier run at 182784c (66 tests, kept as history)

This run was made before the review fixes above. It is not the current result.

| Item | Value |
|---|---|
| Operating system | Linux |
| Python (`python3`) | 3.13.5 |
| Git | 2.47.3 |
| Revision | `feat/epic-1-foundation`, after `1c8fa03` |
| Tested commit | `182784c` |

| Check | Command | Exit | Result |
|---|---|---|---|
| Validator, git mode | `python3 scripts/validate_toolkit.py` | 0 | `file set: git`, 0 warnings |
| Validator, tree mode | `git archive HEAD \| tar -x -C <tmp>`, then `python3 scripts/validate_toolkit.py --root <tmp>` | 0 | `file set: tree` |
| Negative check, ignored file | `touch .env`, then the validator, then remove `.env` | 0 | No finding. `.env` is ignored by `.gitignore` line 10, and git mode audits only tracked and untracked-unignored files |
| Negative check, untracked private path | Create `planning/notes.md` (untracked), then the validator | 1 | `ERROR [toolkit] planning/notes.md: private-only path (private-path: planning directory)` |
| Negative check, forced add | `git add -f .env`, then the validator, then unstage and remove | 1 | `ERROR [toolkit] .env: private-only path (private-path: environment file)` |
| History scan | Manual scan of `git log -p --all` | not applicable | 0 matches (see below) |
| Full suite, Python 3.13.5 | `python3 -m unittest discover -s scripts -p 'test_*.py'` | 0 | Ran 66 tests, OK |
| Full suite, Python 3.11.18 | same command with a Python 3.11 interpreter | 0 | Ran 66 tests, OK; validator exit 0 |

The plan expected the plain `touch .env` check to exit 1. It exits 0 because
git mode skips ignored files. This is the intended design: an ignored file is
never committed, so it is not part of the publishable set. The same file fails
once it is force-added, which is the case that matters. The `planning/`
check shows that an untracked, unignored private path is caught.

### Manual history scan

Run by hand, not by the validator. `git log -p --all` was searched for these
patterns: private key block headers, `ghp_` and `gho_` style GitHub tokens,
`github_pat_`, `sk-ant-`, `AKIA` and `ASIA` access key ids, and `AIza` keys.
Result: 0 matches. The scan is a one-off. It does not run in the validator,
and it cannot find secret formats outside this list.

### Red-then-green test counts

Recovered from earlier Claude Code session transcripts by searching for
`unittest` summary lines. They show the test-first runs for the validator
work. They are not a record of one clean sequence, and the transcripts do not
tie each run to a commit.

| Tests run | Red result | Later result |
|---|---|---|
| 34 | `FAILED (errors=1)` | `OK` |
| 41 | `FAILED (errors=7)` | `Ran 41 tests`, no failure line captured |
| 45 | `FAILED (failures=19)`, then `FAILED (failures=1)` | `Ran 45 tests`, no failure line captured |
| 57 | `FAILED (failures=20, errors=8)` | `Ran 57 tests`, no failure line captured |
| 61 | `FAILED (failures=4, errors=1)` | `OK` |

The commit message for `1c8fa03` records 66 tests passing locally. That
number is from the commit message, not from a transcript line recovered here.
The counts in the table above are incomplete historical fail-first records,
not a full account of every red run.

## Not run

- Windows, including `py` as the launcher.
- Python 3.8 was not exercised. The full suite passed on Python 3.11.18 and 3.13.5.
- Continuous integration. None exists.
- A Claude Code session using any asset (exercised in Claude).
- A consumer project build (verified in Android).
- Detection of confidential prose, such as names of organisations or people.
  This relies on review. See [../repository-boundaries.md](../repository-boundaries.md).
