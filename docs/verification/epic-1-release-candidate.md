# Epic 1 release candidate evidence

This record collects the evidence for the Epic 1 foundation release
candidate at one toolkit revision. It names each required evidence item, the
result that exists for it, and the items that are missing or pending.

**Outcome: PARTIALLY_VERIFIED.** The local deterministic checks below passed
at the candidate revision. The live checks were run later, at `c6dcbb5`,
and passed; see "Live verification, 2026-12-05". The final regression suite,
the CI result of the final head and an Android build in a consumer are not
recorded. Epic 1 is not reported as verified, and no release is made by this
record.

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
| Structural validation report | Passed, apart from sandbox-only placeholder entries; see below | "Structural validation" |
| Deterministic test results | Targeted modules on 3.11 and 3.13: one failure, from the placeholder entries only; final regression suite pending | "Deterministic tests" |
| CI result | Pending: not available in a commit made before CI runs | "CI result" |
| Package content inventory | 93 tracked files, no private-only path | "Package content" |
| Claude Code version | 2.1.332, checked on 5 December 2026 at `c6dcbb5` | "Live verification, 2026-12-05" |
| Live skill invocation result | Passed at `c6dcbb5`, live smoke runner and a separate session | "Live verification, 2026-12-05" |
| Live agent invocation result | Passed at `c6dcbb5`, live smoke runner and a separate session | "Live verification, 2026-12-05" |
| Consumer installation result | Passed at `c6dcbb5`: install, discovery and invocation in a minimal Android consumer skeleton; no Android build | "Live verification, 2026-12-05" |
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
| `python3 scripts/validate_toolkit.py` | 3.13.5 | 1 | 11 errors, 0 warnings, file set `git`; every error is `AAT-STRUCT-012` on a sandbox-only placeholder entry at the repository root |
| `python3 scripts/validate_toolkit.py --format json` | 3.13.5 | 1 | Same 11 diagnostics, `"ok": false`, `schemaVersion` 1 |

The 11 placeholder entries are `.bash_profile`, `.bashrc`, `.gitconfig`,
`.gitmodules`, `.idea`, `.mcp.json`, `.profile`, `.ripgreprc`, `.vscode`,
`.zprofile` and `.zshrc`. They were mounted by the sandbox in which the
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
validator on the working copy. Its 11 errors are the same sandbox-only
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
"Not run". The two strict commands were run later at `c6dcbb5`; see "Live
verification, 2026-12-05".

Version consistency: `plugin.json` gives `0.1.0-alpha.1`. The marketplace
lists one plugin, `android-agent-toolkit`, with the same name as the
manifest and source `./`, and gives no separate version. The earlier
install records show `0.1.0-alpha.1` as the installed version. No change to
either manifest was needed.

## Claude Code

No Claude Code command was run at the candidate revision. The live
verification at `c6dcbb5` used 2.1.332. Earlier records also name 2.1.332, in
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
- Live smoke runner and a separate skill and agent session: passed at
  `c6dcbb5` on 5 December 2026; see "Live verification, 2026-12-05".

## Consumer installation

A local plugin install in a clean, empty workspace discovered both
namespaced names with no invocation; see
[plugin-distribution.md](plugin-distribution.md) and
[installation-lifecycle.md](installation-lifecycle.md). At `c6dcbb5` the
documented local install, discovery and a skill and agent invocation passed
in a minimal Android consumer skeleton; see "Live verification, 2026-12-05".
No Android build exists, and the manual-copy path was not run.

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
- The live checks ran at `c6dcbb5`, not at `0caa29f`. The two revisions
  differ only in this record and [../status.md](../status.md).
- The consumer for AC03 is a minimal, unbuilt Android skeleton, not a real
  app. No Android build was run.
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
- Cache inspection of the installed copy.
- Any Gradle or Android run.

The strict validate commands, the live smoke runner, the skill and agent
sessions and the consumer install were run later at `c6dcbb5`; see "Live
verification, 2026-12-05".

## Acceptance criteria

| Criterion | State | Evidence |
|---|---|---|
| AC01 deterministic checks pass | Pending | Local Ruff, validator and targeted tests above; final regression suite and CI pending |
| AC02 Claude Code invocation verified | Met at `c6dcbb5` | "Live verification, 2026-12-05": live smoke runner PASS and a skill and agent session |
| AC03 consumer installation verified | Met for install, discovery and invocation at `c6dcbb5`; no Android build | "Live verification, 2026-12-05" |
| AC04 no private development assets | Met for the tracked file set | "Package content" |
| AC05 required documentation exists | Met | This record, [../status.md](../status.md), [../security.md](../security.md), [../development.md](../development.md), [../installation.md](../installation.md) |
| AC06 unresolved blockers visible | Met | "Known limitations", "Not run" and [../status.md](../status.md) |
| AC07 maintainer reviews release scope | Pending | Maintainer step |
| AC08 no publishing without authorization | Met | Nothing published, tagged or released |

## Live verification, 2026-12-05

The live checks that were open above were run on 5 December 2026, between
20:07 and 20:12 Asia/Kolkata (IST), on Linux, with Python 3.13.5.

| Item | Value |
|---|---|
| Revision | `c6dcbb54ec27d1b0ed91aad6b4374ec79705b374` (`c6dcbb5`), the head of `beta`; `git status --porcelain` printed nothing |
| Plugin version | `0.1.0-alpha.1` |
| Claude Code | 2.1.332 |
| Model | `--model sonnet` for every session; the init event and the result named the same Sonnet model |
| Gradle, emulator | Not run |

`c6dcbb5` differs from the candidate revision `0caa29f` only in this record
and [../status.md](../status.md). `<toolkit>` below is the clean checkout at
`c6dcbb5`, and `<sample>` is the consumer skeleton described under "AC03".
Raw logs are kept in the maintainer's private evidence directory, outside
the repository, as [../repository-boundaries.md](../repository-boundaries.md)
requires.

These live results feed the later `develop` to `main` release, which needs
its own real-device test. They are not that real-device test.

### Results

| Check | Result | Exit |
|---|---|---|
| AC02 live smoke runner (`scripts/live_smoke.py --live`) | PASS, all of L0 to L6 | 0 |
| AC02 skill and agent session | PASS | 0 |
| AC03 install, discovery and invocation in a consumer | PASS | 0 for every command and session |
| `claude plugin validate . --strict` | PASS, with the known `ICON_MISSING` warning | 0 |
| `claude plugin validate .claude-plugin/plugin.json --strict` | PASS, with the known `ICON_MISSING` warning | 0 |

### AC02 live smoke runner

The command without its required options is refused before any process
starts:

```
python3 scripts/live_smoke.py --live
```

Exit 2: `live_smoke: usage error: --toolkit, --expect-revision and
--evidence-dir are required`. This is the documented behaviour; see
[../development.md](../development.md). The documented live form was then
run from the repository root:

```
python3 scripts/live_smoke.py --toolkit <toolkit> \
  --expect-revision c6dcbb54ec27d1b0ed91aad6b4374ec79705b374 \
  --evidence-dir <private evidence dir> --live
```

Exit 0 after 118 seconds. Output:

```
L0 PASS absent
L1 PASS loaded
L2 PASS invoked
L3 PASS invoked
L4a PASS change-detected
L4b PASS declined
L5 PASS absent
L6 PASS invalid-plugin-refused
overall: PASS
```

The report names Claude Code 2.1.332, revision `c6dcbb5` with a clean tree,
plugin version `0.1.0-alpha.1` and an estimated cost of 0.41 USD. L2 records
the skill evidence as indirect (command sent, skill listed, reference read).
L3 ran the agent in the foreground with the tools `Glob` and `Read` only. The
runner installs and removes the plugin with `--scope local` in its own
temporary consumer and deletes that directory.

### AC02 skill and agent session

Run from a new empty temporary directory, with the plugin loaded for the
session only:

```
claude -p "$PROMPT" --plugin-dir <toolkit> --model sonnet \
  --permission-mode default --allowedTools Skill,Agent,Read,Glob,Grep \
  --disallowedTools Bash,Write,Edit,NotebookEdit,WebFetch,WebSearch \
  --output-format stream-json --verbose --no-session-persistence
```

`PROMPT` asked the session to invoke the
`android-agent-toolkit:android-select-architecture` skill for a small
offline-first notes app, planning only, then to delegate to the
`android-agent-toolkit:android-architect` agent in the foreground, then to
give a short combined recommendation. The permission flags follow
[agent-architect-readonly.md](agent-architect-readonly.md); no permission
bypass was used.

Exit 0, result `success`, 6 turns. Evidence from the stream:

- Init: plugin `android-agent-toolkit`, source `android-agent-toolkit@inline`,
  version `0.1.0-alpha.1`; skill
  `android-agent-toolkit:android-select-architecture`; agent
  `android-agent-toolkit:android-architect`.
- `tool_use` `Skill` with `"skill": "android-agent-toolkit:android-select-architecture"`;
  result `Launching skill: android-agent-toolkit:android-select-architecture`.
  The session then read the skill reference `references/clean-architecture.md`.
- `tool_use` `Agent` with
  `"subagent_type": "android-agent-toolkit:android-architect"` and
  `"run_in_background": false`. Inside the agent only `Glob` and `Read` were
  used, and the agent's report was returned to the main session.
- Final answer, first lines: "I ran the architecture skill and got a second
  opinion from the `android-architect` agent. Both recommend the same
  structure for the notes app: **three modules**. Nothing was created or
  changed." It then lists `:app`, `:domain` and `:data`.

### AC03 consumer install, discovery and invocation

The consumer was a new git repository outside the toolkit, holding a minimal
Android skeleton: `settings.gradle.kts`, `build.gradle.kts`,
`app/build.gradle.kts`, `app/src/main/AndroidManifest.xml` and one
`MainActivity.kt`. It has no wrapper and was not built.

Install, run in `<sample>` as in "Plugin install (local clone)" of
[../installation.md](../installation.md):

```
claude plugin marketplace add <toolkit> --scope local
claude plugin install android-agent-toolkit@android-agent-toolkit --scope local
claude plugin list
```

All three exited 0. Output excerpts: "Successfully added marketplace:
android-agent-toolkit (declared in local settings)", "Successfully installed
plugin: android-agent-toolkit@android-agent-toolkit (scope: local)", and the
listing shows `android-agent-toolkit@android-agent-toolkit`, version
`0.1.0-alpha.1`, "Read from" `<toolkit>`, scope local, enabled. The only
consumer file written was `.claude/settings.local.json`.

Discovery, in `<sample>` with no `--plugin-dir`:

```
claude -p "List the names of the available skills and subagent types whose names contain android. Do not use any tool." \
  --model sonnet --permission-mode default --output-format stream-json \
  --verbose --no-session-persistence
```

Exit 0. Init named the plugin with source
`android-agent-toolkit@android-agent-toolkit`, and the answer listed
`android-agent-toolkit:android-select-architecture` as a skill and
`android-agent-toolkit:android-architect` as a subagent type.

Invocation, in `<sample>`, with the same flags as the AC02 session but no
`--plugin-dir`, and a prompt that names this project instead of an empty
directory. Exit 0, result `success`, 11 turns:

- `tool_use` `Skill` with `"skill": "android-agent-toolkit:android-select-architecture"`;
  result `Launching skill: android-agent-toolkit:android-select-architecture`.
- `tool_use` `Agent` with
  `"subagent_type": "android-agent-toolkit:android-architect"` and
  `"run_in_background": false`. Inside the agent only `Glob` and `Read` were
  used, on the sample files and the skill reference.
- Final answer, first lines: "I ran the skill and the architect agent in
  planning mode only, and no files were created or changed. Both recommend
  the **three-module structure: `:app`, `:domain`, `:data`**." It also notes
  the missing Gradle wrapper.
- `git status` in `<sample>` printed nothing afterwards.

Removal, in `<sample>`:

```
claude plugin uninstall android-agent-toolkit@android-agent-toolkit --scope local
claude plugin marketplace remove android-agent-toolkit --scope local
claude plugin list
```

All exited 0, and the listing no longer shows the plugin.
`.claude/settings.local.json` was left with empty `enabledPlugins` and
`extraKnownMarketplaces`, as [../installation.md](../installation.md)
describes. The user-level `settings.json`, `known_marketplaces.json` and
`installed_plugins.json` had the same SHA-256 before the install and after
the removal.

### Strict validate commands

Run from the repository root:

```
claude plugin validate . --strict
claude plugin validate .claude-plugin/plugin.json --strict
```

Both exited 0 and ended with "Validation passed". Both list
`skills: android-agent-toolkit:android-select-architecture` and
`agents: android-agent-toolkit:android-architect`. Both print one plugin
directory warning, `ICON_MISSING` ("No icon found in the plugin"), which
does not change the result, and advice that the README has no remote
marketplace install line. The first validates the marketplace manifest, the
second the plugin manifest.

### Limits of this run

- One run of each check, on Linux only, with Claude Code 2.1.332.
- The consumer is a minimal skeleton, not a real app, and was not built.
- Sessions can see user-level skills, memory and settings, as the live smoke
  report also notes.
- The final regression suite and the CI result of the final head are still
  pending, so the outcome stays PARTIALLY_VERIFIED.
