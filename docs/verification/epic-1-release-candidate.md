# Epic 1 release candidate evidence

This record collects the evidence for the Epic 1 foundation release
candidate at one toolkit revision. It names each required evidence item, the
result that exists for it, and the items that are missing or pending.

**Outcome: PARTIALLY_VERIFIED.** The local deterministic checks below passed
at the candidate revision. The final regression suite, the CI result of the
final head, a live skill and agent run of the candidate revision and an
install in a real Android consumer repository are not recorded. Epic 1 is
not reported as verified, and no release is made by this record.

Nothing was published, tagged or released. Publishing a release needs a
separate, explicit maintainer authorization.

## Candidate revision

| Item | Value |
|---|---|
| Candidate revision checked | `0caa29fce769d3b4a758325a3d844c2898dbdd0d` (`0caa29f`), the head of `beta` after the onboarding documentation was merged |
| Plugin version | `0.1.0-alpha.1` in `.claude-plugin/plugin.json` |
| Working tree | `git status --porcelain` printed nothing |
| Date | 5 December 2026 |
| Operating system | Linux |
| Python | 3.11.18 and 3.13.5 |
| Ruff | 0.17.6, as pinned in `ruff.toml` |

The commit that adds this record and updates [../status.md](../status.md)
comes after the candidate revision. It changes only those two documentation
files, so the checked files of the toolkit, its scripts, schemas and
manifests are the same at both commits. Which commit is named the release
candidate, and how later documentation-only commits are listed, is a
maintainer decision; see "Known limitations".

## Required evidence

| Evidence item | Result | Where |
|---|---|---|
| Repository baseline assessment | Public statement only; see below | This record |
| Current toolkit revision | `0caa29f`, version `0.1.0-alpha.1` | "Candidate revision" |
| Structural validation report | Passed, apart from session-only placeholder entries; see below | "Structural validation" |
| Deterministic test results | Targeted modules on 3.11 and 3.13: one failure, from the placeholder entries only; final regression suite pending | "Deterministic tests" |
| CI result | Pending: not available in a commit made before CI runs | "CI result" |
| Package content inventory | 93 tracked files, no private-only path | "Package content" |
| Claude Code version | 2.1.332 in the latest earlier records; not checked at the candidate revision | "Claude Code" |
| Live skill invocation result | Earlier revision only; no live runner result at the candidate revision | "Live invocation" |
| Live agent invocation result | Earlier revision only; no live runner result at the candidate revision | "Live invocation" |
| Consumer installation result | Discovery in an empty workspace only; no real Android consumer | "Consumer installation" |
| Known limitations | Listed | "Known limitations" |
| Security review summary | Summary of the documented boundaries | "Security summary" |

## Repository baseline assessment

The detailed baseline assessment is kept in the maintainer's private
workspace and is not published. The public statement is this: the candidate
revision holds only the asset types that
[../repository-boundaries.md](../repository-boundaries.md) lists as public,
holds no Android application or Gradle project, and passes the structural
validator, which checks the publishable file set for private-only paths,
likely secrets and author-machine paths.

## Structural validation

Run from the repository root at the candidate revision:

| Command | Python | Exit | Result |
|---|---|---|---|
| `ruff check --no-cache .` | not applicable | 0 | "All checks passed!" |
| `python3 scripts/validate_toolkit.py` | 3.13.5 | 1 | 11 errors, 0 warnings, file set `git`; every error is `AAT-STRUCT-012` on a session-only placeholder entry at the repository root |
| `python3 scripts/validate_toolkit.py --format json` | 3.13.5 | 1 | Same 11 diagnostics, `"ok": false`, `schemaVersion` 1 |

The 11 placeholder entries are `.bash_profile`, `.bashrc`, `.gitconfig`,
`.gitmodules`, `.idea`, `.mcp.json`, `.profile`, `.ripgreprc`, `.vscode`,
`.zprofile` and `.zshrc`. They were mounted by the tool session in which the
checks ran, are not tracked and are not part of the repository. No other
diagnostic was reported. A validator run on a clean clone without those
entries is not recorded here and is pending with the final regression suite.

## Deterministic tests

| Command | Python | Exit | Result |
|---|---|---|---|
| `python3.11 -m unittest scripts.test_validate_toolkit scripts.test_installation_docs` | 3.11.18 | 1 | 415 tests, 1 failure |
| `python3.13 -m unittest scripts.test_validate_toolkit scripts.test_installation_docs` | 3.13.5 | 1 | 415 tests, 1 failure |

`scripts.test_installation_docs` is included because it reads
[../status.md](../status.md), which this record changes.

The one failure on both versions is
`PluginStructureCase.test_real_repository_validates`, which runs the
validator on the working copy. Its 11 errors are the same session-only
placeholder entries as under "Structural validation"; no other test failed.
The tests were run on the working tree with this record and the
[../status.md](../status.md) change in place. A passing run of this test on a
clean clone is pending with the final regression suite.

Not run here: the final regression suite, which is the full suite command in
[../development.md](../development.md) on Python 3.11 and 3.13, and the
`HAS_GIT` check in [../ci.md](../ci.md). Both are pending. AC01 cannot be
claimed until they pass.

## CI result

Pending. The result of the CI workflow on the final head cannot exist in a
commit made before CI runs, so it is not recorded here. It is to be read
from the pull request checks after they finish.

## Package content

A plugin install copies the plugin root, which is the repository root, into
the Claude Code plugin cache; see
[plugin-distribution.md](plugin-distribution.md). From a clean clone the
copy is the tracked file set. `git ls-files` at the candidate revision lists
93 files:

| Location | Files |
|---|---|
| repository root | 7: `.gitattributes`, `.gitignore`, `CONTRIBUTING.md`, `LICENSE`, `NOTICE`, `README.md`, `ruff.toml` |
| `.claude-plugin/` | 2: `marketplace.json`, `plugin.json` |
| `.claude/` | 4: `CLAUDE.md`, `agents/android-architect.md`, `skills/android-select-architecture/SKILL.md`, `skills/android-select-architecture/references/clean-architecture.md` |
| `.github/workflows/` | 1: `ci.yml` |
| `docs/` | 24, including `docs/verification/` and `docs/decisions/` |
| `schemas/` | 44: two schemas and their valid and invalid examples |
| `scripts/` | 10: `aat.py`, `check_claude_code.py`, `live_smoke.py`, `validate_toolkit.py` and six test modules |
| `templates/` | 1: `consumer-claude-guidance.md` |

Every path falls in a public category of
[../repository-boundaries.md](../repository-boundaries.md). No tracked path
names planning, prompts, transcripts, personal settings, `.env` files or
other private-only categories; a search of `git ls-files` for those names
printed nothing. The two strict `claude plugin validate` commands and an
inspection of the cache copy at the candidate revision were not run; see
"Not run".

Version consistency: `plugin.json` gives `0.1.0-alpha.1`. The marketplace
lists one plugin, `android-agent-toolkit`, with the same name as the
manifest and source `./`, and gives no separate version. The earlier
install records show `0.1.0-alpha.1` as the installed version. No change to
either manifest was needed.

## Claude Code

No Claude Code command was run for this record. The most recent recorded
version is 2.1.332, in
[installation-lifecycle.md](installation-lifecycle.md),
[plugin-manifest.md](plugin-manifest.md) and
[plugin-distribution.md](plugin-distribution.md).

## Live invocation

- Skill: `android-select-architecture` was invoked through the local plugin
  on 2 December 2026, at an earlier revision; see
  [skill-architecture-selection.md](skill-architecture-selection.md).
- Agent: `android-architect` was invoked through the local plugin on
  2 December 2026, at an earlier revision; see
  [agent-architect-readonly.md](agent-architect-readonly.md).
- Live smoke runner: `scripts/live_smoke.py` has deterministic stub tests
  only. No live run with `--live` is recorded, at the candidate revision or
  any other.

AC02 is therefore not claimed for the candidate revision.

## Consumer installation

A local plugin install in a clean, empty workspace discovered both
namespaced names with no invocation; see
[plugin-distribution.md](plugin-distribution.md) and
[installation-lifecycle.md](installation-lifecycle.md). No install in a real
Android consumer repository, by plugin or by manual copy, is recorded, and
no Android build exists. AC03 is not claimed.

## Security summary

Summarised from [../security.md](../security.md), which adds the links:

- The architect agent is read-only by its tool allowlist (`Read`, `Glob`,
  `Grep`), enforced by the validator. The allowlist is not an isolation
  layer, and the skill runs with the permissions of the main session.
- The validator checks the publishable file set for private-only paths,
  likely secrets, author-machine paths, symbolic links and links that leave
  the repository. It cannot detect confidential prose, unknown secret
  formats or secrets in git history.
- CI has `contents: read`, uses no secrets, pins actions to commits and starts
  no Claude Code session.
- The live smoke runner starts nothing without `--live`, refuses when `CI` is
  set, and keeps its redacted evidence private.
- A plugin install from a working copy also copies untracked and ignored
  files; install from a clean clone.

No new security finding was made for this record.

## Known limitations

- The final regression suite, the `HAS_GIT` check and a validator run on a
  clean clone are pending.
- The CI result of the final head is pending.
- No live skill or agent run at the candidate revision; no live smoke run at
  all. AC02 is not met.
- No install in a real Android consumer repository and no Android build.
  AC03 is not met.
- Tested only on Linux. Windows and macOS are not tested for this candidate.
- `docs/ci.md` still says the CI test step does not include
  `scripts.test_live_smoke`; the workflow at the candidate revision does
  include it. The page is to be corrected in a separate change.
- Maintainer decision: this record names `0caa29f` as the candidate revision
  and treats the commit that adds the record as a documentation-only commit
  after it. The maintainer decides which commit is the release candidate.
- Maintainer decision: the public statement under "Repository baseline
  assessment" stands in for the private assessment. The maintainer decides
  whether it is enough.
- The maintainer reviews the release scope (AC07) and authorizes any
  publication (AC08). Neither has happened.

## Not run

- Final regression suite on Python 3.11 and 3.13.
- `HAS_GIT` check from [../ci.md](../ci.md).
- Validator text and JSON output on a clean clone.
- CI on the final head.
- The two strict `claude plugin validate` commands at the candidate
  revision.
- Package installation smoke test and cache inspection at the candidate
  revision.
- `scripts/live_smoke.py --live` on the candidate revision.
- Any Claude Code session, Gradle or Android run.

## Acceptance criteria

| Criterion | State | Evidence |
|---|---|---|
| AC01 deterministic checks pass | Pending | Local Ruff, validator and targeted tests above; final regression suite and CI pending |
| AC02 Claude Code invocation verified | Not met | Earlier revision only; no live run at the candidate revision |
| AC03 consumer installation verified | Not met | Empty workspace discovery only |
| AC04 no private development assets | Met for the tracked file set | "Package content" |
| AC05 required documentation exists | Met | This record, [../status.md](../status.md), [../security.md](../security.md), [../development.md](../development.md), [../installation.md](../installation.md) |
| AC06 unresolved blockers visible | Met | "Known limitations", "Not run" and [../status.md](../status.md) |
| AC07 maintainer reviews release scope | Pending | Maintainer step |
| AC08 no publishing without authorization | Met | Nothing published, tagged or released |
