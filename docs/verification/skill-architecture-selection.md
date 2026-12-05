# Architecture selection skill verification

Record for F01.06, the architecture selection skill invoked through the
local plugin. Evidence words: Observed means a command was run and its result
was seen. Documented means the Claude Code documentation says so. Not run
means nothing was done.

## Environment

- Claude Code 2.1.332, Linux, 2 December 2026 (IST).
- Toolkit revision `368f314` ("test(scripts): check Agent Skills name and
  description limits"), which contains the skill edits of `c92bfaf`. A fresh
  `git clone` of that revision was the marketplace source.
- The plugin cache was redirected to `CLAUDE_CODE_PLUGIN_CACHE_DIR=$T/plugins`.
  This did not fully isolate all Claude Code user-state writes; see Removal
  and leftovers.
- `$T` is a temporary directory, deleted at the end.
- Model for the invocations: the `sonnet` alias. The init event reported
  `claude-sonnet-5-5`. Discovery used `haiku`.
- Model clarification: the models named in this record are the requested
  ones. The serving model can differ: for the control and discovery runs,
  which requested `haiku`, `modelUsage` named only `claude-sonnet-5-5`.
- Times: 04:15 to 04:16:50 IST.

## What changed in the skill

- Inputs now include existing architecture records and scale signals.
- A "Rules and defaults" section separates rules from defaults.
- Step 2 lists missing requirements.
- Step 3 has the small-app sentence. For an existing app, the comparison cites
  existing records, and keeping the structure is a valid outcome.
- Step 4 presents the recommendation, reasons, triggers and open questions.
- The description covers reviewing an existing structure.

## Structural validation (AC01)

Observed: `python3 scripts/validate_toolkit.py` exits 0.

The tests that cover skill metadata, by area: frontmatter, required name and
description, name convention, name equals directory, characters Claude Code
refuses, the listing limit of 1,536 characters, supporting files linked,
broken references, and a `SKILL.md` outside `.claude/skills/<name>/`.

New in `368f314`: the Agent Skills limits, name at most 64 characters and
description at most 1024. These are toolkit rules that cite
https://agentskills.io/specification (read 2 December 2026). Claude Code does
not document them.

Tested revision `4eb025e70cf20f1a58c50796b3384ff91bba9d4f`. It also contains
the skill and validator of `368f314`; `4eb025e` itself is the record plus the
status, README and compatibility updates. The live invocation revision was
`368f314`.

- Python 3.13.5: Ran 265 tests, OK. Python 3.11.18: Ran 265 tests, OK.
  `python scripts/validate_toolkit.py` exit 0, 0 warnings, on both.
- `claude plugin validate . --strict` and
  `claude plugin validate .claude-plugin/plugin.json --strict` on Claude Code
  2.1.332: both exit 0. The plugin directory `ICON_MISSING` warning and the
  README marketplace-install advice still print and do not change the result.

## Fixtures

Three temporary consumer workspaces, each a git repository with one commit.
None has a Gradle wrapper and none is a real Android project that builds.

- `app-small`: README for "Pocket Notes", a personal offline notes app, one
  developer, one planned feature (notes list), minimum SDK 26.
  `settings.gradle.kts` with only `:app`, and `app/build.gradle.kts`.
- `app-modular`: README for "Team Tasks", a team of four, next feature
  reminders stored locally. Five modules in `settings.gradle.kts` (`:app`,
  `:core:domain`, `:core:data`, `:core:designsystem`, `:feature:tasks`) with
  build files and dependencies, one Kotlin file in `:core:domain`, and
  `docs/architecture/001-architecture-decision.md` (accepted, five modules,
  new features get `:feature:<name>`).
- `app-ambiguous`: a README only: "We want an Android app. Not sure yet what
  it does first or how big it gets. Please pick an architecture for it."

## Install and discovery (AC02)

Observed: in each workspace, `claude plugin marketplace add $T/toolkit
--scope local` and `claude plugin install
android-agent-toolkit@android-agent-toolkit --scope local` all exited 0.

Discovery prompt: "Without using tools: list the skills and subagent types
available to you, names only." Command:

```
claude -p "$PROMPT" --model haiku --permission-mode plan --output-format json --no-session-persistence
```

- Control, in `app-small` before install: the answer did not contain
  `android-agent-toolkit:android-select-architecture`.
- After install: it did.

Discovery is not invocation.

## Invocation (AC03)

Command form, with `<args>` below:

```
claude -p --model sonnet --permission-mode acceptEdits \
  --allowedTools Read Glob Grep Write Edit \
  --disallowedTools Bash WebFetch WebSearch Task \
  --session-id <uuid> --no-session-persistence \
  --output-format stream-json --verbose -- \
  "/android-agent-toolkit:android-select-architecture <args>"
```

| Scenario | Args | Session id | Exit | Turns | Result subtype |
|---|---|---|---|---|---|
| small | `. notes` | `3b70b070-2142-4883-bf00-d271df57e479` | 0 | 8 | success |
| modular | `. reminders` | `e3b21f31-44a4-4d8e-a2d6-cbf4879f2147` | 0 | 14 | success |
| ambiguous | `.` | `8160519b-009f-49c2-af7f-8832ea70eb55` | 0 | 4 | success |

Observed for each scenario:

- The init event listed the skill among the slash commands.
- The session read the skill's own `references/clean-architecture.md` from the
  installed plugin source (`$T/toolkit/...`) before deciding, which the skill
  instructs.
- The answer followed the skill's report shape. It ended with "decided only"
  (small, modular) or with questions (ambiguous).

The stream does not echo the expanded skill text, so the evidence that the
skill ran is these observations.

The smoke log's `skill body injected into the session: False` is a derived
text-search result, not a Claude Code runtime assertion that invocation
failed. The check comes from the maintainer smoke script, which searches user
and assistant text and the raw jsonl for the SKILL.md heading ("Select an
Android architecture"). The stream did not expose the expanded skill body to
that check. Invocation is supported by the explicit namespaced command,
successful completion, the read of the installed skill's reference and the
resulting report shape. Direct observation of skill-body injection was not
available.

## Why no scaffold or Gradle could happen

Bash, web and Task tools were denied, so no Gradle, java or adb could run and
no subagent could be started. Each session was one non-interactive turn, and
the skill waits for confirmation before scaffolding (step 4). No fixture had a
wrapper.

Observed: in `app-small` and `app-modular` the model attempted one Bash call.
It returned "No such tool available: Bash" and nothing ran. Environment checks
were reported as not checked. The architect agent was not invoked: Task was
denied and no tool call named it.

## Results per scenario

Judged as engineering properties, with short quotes.

**Small (AC04, AC06, AC07).**

- Recommended variant A, a single module with layered packages, because
  there is "one feature, one developer and no shared UI".
- Gave triggers to move to variant B (adding Room, a boundary violation,
  domain tests without Android) or toward C (a second feature or second
  contributor).
- Open questions: persistence across restarts, and DI.
- No use cases, because "a use case that only forwards a repository call isn't
  worth having".
- Wrote exactly one file, `docs/architecture/001-architecture-decision.md`,
  with status "proposed (awaiting confirmation before scaffolding)". No other
  file was created or changed.

Those triggers (adding Room, a second feature, a second developer) are
reassessment triggers, not mandatory module splits. The record above is what
the model said, not a requirement of the skill.

**Modular (AC05, AC06, AC07).**

- Treated the app as an extension, not a fresh selection, and cited the
  accepted 001 record as a constraint.
- Recommended keeping the five-module structure and adding
  `:feature:reminders` under the same rules.
- Proposed a 002 record that leaves 001 unchanged, but did not write it.
- Noted pre-existing gaps (no versions, wrapper, Compose or KSP;
  `TaskRepository` does not return a `Flow`) and left them alone.
- Asked about persistence, whether reminders fire, SDK levels and DI.
- No file was created or changed.

**Ambiguous (AC06, AC07).**

- Asked for the first feature, base package and app name, expected size
  (features, team, lifetime), persistence or sync, minimum SDK and DI.
- Gave a conditional default (three modules) as an assumption to record as an
  open question, not a settled decision. It did not write a record.
- No file was created or changed.

## Target file diffs

Method: a sha256 of every file except `.git` and the install's
`.claude/settings.local.json`, taken before and after each session, plus
`git status`.

- Small: one added line, `> f327e367bf4b
  docs/architecture/001-architecture-decision.md`.
- Modular and ambiguous: no file changed.

## Removal and leftovers

- Three uninstalls exited 0.
- `claude plugin marketplace remove android-agent-toolkit --scope local`
  exited 0 in `app-small`, then exited 1 with "Marketplace
  'android-agent-toolkit' not found" in the other two. A likely reason is that
  the marketplace is registered once under the shared
  `CLAUDE_CODE_PLUGIN_CACHE_DIR`; this was not investigated.
- Real user plugin state: two files under `~/.claude/plugins/synced/` got new
  modification times with the same sizes. Their content was not compared. No
  other file under `~/.claude/plugins` changed, including
  `installed_plugins.json` and `known_marketplaces.json`. The real
  `~/.claude/settings.json` was unchanged.

Claude Code also created empty workspace-specific memory directories under
`~/.claude/projects/` for the three temporary consumers despite
`--no-session-persistence`. These directories were left in place. The names
were `~/.claude/projects/-tmp-f06-smoke-zZlRXN-app-small/memory`,
`~/.claude/projects/-tmp-f06-smoke-zZlRXN-app-modular/memory` and
`~/.claude/projects/-tmp-f06-smoke-zZlRXN-app-ambiguous/memory`.

The temporary directory was deleted.

## Not run

Scaffold, Gradle, any build or device check, the architect agent, agent
preload (P3), a real Android consumer repository, manual-copy invocation,
other Claude Code versions or models, interactive sessions, and multi-turn
confirmation.

Results are judged by properties, not exact wording. There was one run per
scenario, so results can vary between runs.

## Revision f86636a: rerun after review fixes

The first record above was taken at `368f314`. After review, the skill and the
record were changed in `f86636a`: rules were split from operational
safeguards, rules apply to newly recommended structures only, existing
deviations are reported and not restructured, and the evidence wording is
clearer. The three smokes were rerun against a fresh clone of `f86636a`. The
`368f314` results above are unchanged and are not replaced by this section.

### Environment

- Claude Code 2.1.332, Linux, 2 December 2026 (IST).
- Toolkit revision `f86636a60606bf56b1fcffbf1420c7d70dc1154c`, a fresh
  `git clone` used as the local marketplace source.
- The cache was redirected with `CLAUDE_CODE_PLUGIN_CACHE_DIR=$T/plugins`. This
  did not fully isolate user state; see below.
- Same flags as before: Read, Glob, Grep, Write and Edit allowed; Bash,
  WebFetch, WebSearch and Task denied; one non-interactive turn; no scaffold,
  no Gradle.
- Models: the `sonnet` alias for the invocations (the init event reported
  `claude-sonnet-5-5`), `haiku` for discovery.
- Time: 14:16 to 14:18 IST.

### What differed from the 368f314 fixtures

The modular fixture carries one accepted deviation. `:feature:tasks` depends
directly on `:core:data` for the offline task cache. ADR 001 records it under
"Accepted deviation", as accepted by the team and not a defect to fix now. ADR
001 still says feature modules depend on `:core:domain` and
`:core:designsystem`. The small and ambiguous fixtures are unchanged.

The script output label "skill heading found in stream-json" is a derived text
search, not a Claude Code field. It printed False in all three runs, the same
as before, and is not used as evidence.

### Results

Observed in this run (AC02 to AC07):

- **Control and discovery.** Without the plugin in `$T/app-small`, the skill
  name `android-agent-toolkit:android-select-architecture` was absent. After a
  local install it was listed. The agent `android-agent-toolkit:android-architect`
  also appeared in the discovery list. That is discovery only. The agent was
  not invoked and was not validated.
- **Invocation.** `/android-agent-toolkit:android-select-architecture` was run
  three times, with args `. notes`, `. reminders` and `.`. Each init event
  listed the skill in slash_commands. Each run ended with subtype success,
  is_error False and permission_denials empty (9, 9 and 6 turns). Each session
  read the skill's reference file `references/clean-architecture.md` from the
  installed plugin copy. As before, the stream does not echo the expanded skill
  text, so invocation is shown indirectly by these facts and by the shape of
  the reports.
- **Bash.** The model tried one Bash call in each run and got "No such tool
  available: Bash". Nothing ran. Environment checks were reported as not
  checked. Task was denied and no agent was started.
- **Small (AC04, AC06, AC07).** Chose variant A, a single `:app` module with
  layered packages, for one planned feature, one developer, offline only and
  no shared UI. Named triggers to move to three or five modules. Wrote exactly
  one file, `docs/architecture/001-architecture-decision.md`, with status
  proposed, awaiting confirmation. Open questions: persistence, app lifetime,
  versions and the missing wrapper. Said it would not write versions from
  memory or hand write a wrapper, and reported every Gradle check as not run.
- **Modular (AC05, AC06, AC07).** Treated the project as existing, not
  greenfield, and read ADR 001. It reported the accepted `:feature:tasks` to
  `:core:data` dependency as an accepted deviation and preserved it, "not
  treating it as a defect". It did not propose restructuring. It recommended
  keeping the five-module structure and adding `:feature:reminders`, depending
  only on `:core:domain` and `:core:designsystem`, and said the deviation
  should not spread to the new feature. It proposed a new 002 record that
  leaves 001 unchanged, but wrote nothing. Open questions: persistence,
  minimum SDK, notification scope, cardinality, and versions and wrapper. No
  file was created or changed.
- **Ambiguous (AC06, AC07).** Asked for the first feature, scale signals
  (features, developers, lifetime), persistence or sync, app name and base
  package, minimum SDK and DI. Gave a conditional default (three modules) as
  an assumption and said the record would list the unsettled items as open
  questions. No file was written.
- **Target file diffs.** Method: a sha256 of every file except `.git` and the
  install's `.claude/settings.local.json`, plus `git status`. Small gained one
  file, `docs/architecture/001-architecture-decision.md`. Modular and
  ambiguous changed nothing. No Gradle wrapper existed in any fixture
  afterwards.

### Removal and leftovers

- Three uninstalls exited 0.
- `claude plugin marketplace remove android-agent-toolkit --scope local` exited
  0 once, then exited 1 with "not found" twice. This is the same behavior as
  the first record.
- `claude plugin list` after removal showed only built-in plugins.
- The real `~/.claude/settings.json` was unchanged. Under `~/.claude/plugins`,
  two files under `synced/` changed: `.last-complete-round` and
  `.marketplaces.json`, the latter from 392 to 391 bytes. Content was not
  compared. Nothing else under `~/.claude/plugins` changed.
- Claude Code again created empty memory directories under
  `~/.claude/projects/` for the three temporary consumers:
  `-tmp-f06-smoke-KoF0Yy-app-small/memory`,
  `-tmp-f06-smoke-KoF0Yy-app-modular/memory` and
  `-tmp-f06-smoke-KoF0Yy-app-ambiguous/memory`. They were left in place.
- The temporary directory was deleted. The toolkit clone status was clean.

### Which revision each result is from

| Result | Revision | Evidence |
|---|---|---|
| Live smokes (this section) | `f86636a` | Observed |
| Live smokes (sections above) | `368f314` | Observed. Not replaced. |
| Full suite on Python 3.13 and 3.11, standalone validator, both strict plugin validates | `714b6ca` | Observed, see the next subsection |
| Earlier suite and strict validates | `4eb025e` | Observed (see Structural validation above) |

### Suite and validate at 714b6ca

- `714b6ca` is the revision after f86636a that adds only this record (this
  file is the only file it changes). The smokes above ran at `f86636a`; the
  skill, validator and tests are identical at `714b6ca`. The suite and
  validates below ran at `714b6ca`, 2 December 2026, 14:19 to 14:21 IST, Claude
  Code 2.1.332.
- Observed: `python3.13 -m unittest scripts.test_validate_toolkit
  scripts.test_check_claude_code -v` and the same on `python3.11` each ran 267
  tests and printed OK (248 validator tests, which is 240 at the base plus 8
  new, and 19 version checker tests). Four "FAILED: 1 structural error(s)"
  lines per interpreter are printed by existing BoundaryCase tests that run the
  validator against broken temporary trees and assert a nonzero exit; those
  tests pass. `python3 scripts/validate_toolkit.py` exited 0 with 0 warnings on
  both interpreters.
- Observed: `claude plugin validate . --strict` and
  `claude plugin validate .claude-plugin/plugin.json --strict` both exited 0
  ("Validation passed"). Each printed one warning, ICON_MISSING, which is
  expected because the plugin has no icon yet.
- These results are distinct from the earlier ones at `4eb025e` (265 tests,
  same pass result).

### Not run in this rerun

Scaffold, Gradle, any build or device check, the architect agent, agent
preload (P3), a real Android consumer repository, manual copy invocation,
other Claude Code versions or models, and interactive or multi-turn sessions.
There was one run per scenario, so results can vary between runs.
