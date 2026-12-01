# Plugin loading smoke test

This records a local test of whether Claude Code can load this toolkit's skill
and agent as a plugin. It was run for F01.03 from a scratch directory outside
this repository. Nothing was added to the repository to run it.

## Result in one paragraph

On Claude Code 2.1.332, a plugin whose manifest points at the toolkit's existing
`.claude/skills/` and `.claude/agents/` paths loaded with `--plugin-dir` and
from a local marketplace. The model's answer named the skill and the agent in
both cases, and did not name them without the plugin. The skill and the agent
were not invoked. This is discovery evidence for a scratch copy, not for the
installed repository assets.

## Environment

| Item | Value |
|---|---|
| Claude Code | 2.1.332 |
| Run by | The maintainer, on 1 December 2026, about 06:07 to 06:08 IST |
| Toolkit revision copied | `ef218bb9a5a4212a7f5a56154030633d7619a68c` (clean tree) |
| Model for `-p` runs | `haiku` |
| Raw output | Kept by the maintainer outside this repository (`*.cmd`, `*.out`, `*.err`, `*.code` per case) |

`$SCRATCH` stands for a new empty directory outside this repository. All
paths below are relative to it.

## Setup

Four plugin copies and one marketplace were built under `$SCRATCH`:

| Directory | Contents |
|---|---|
| `aat-smoke/` | Skill and agent copied to `.claude/skills/` and `.claude/agents/`. Manifest `name` `aat-smoke`, with path keys (below) |
| `aat-smoke-broken/` | Same as `aat-smoke/`, plus one unclosed flow-sequence line added to the skill's frontmatter |
| `aat-smoke-root/` | Skill and agent copied to root `skills/` and `agents/`. Manifest `name` `aat-smoke-root`, no path keys |
| `mkt/` | `.claude-plugin/marketplace.json` with one plugin whose `source` is `./aat-smoke` (the plugin directory is inside `mkt/`) |
| `work/` | Empty working directory used for the marketplace case |

Manifest of `aat-smoke/.claude-plugin/plugin.json`:

```json
{
  "name": "aat-smoke",
  "version": "0.0.0",
  "description": "F01.03 smoke",
  "skills": "./.claude/skills/",
  "agents": ["./.claude/agents/android-architect.md"]
}
```

Marketplace `mkt/.claude-plugin/marketplace.json`:

```json
{
  "name": "aat-smoke-mkt",
  "owner": { "name": "aat-smoke" },
  "plugins": [
    { "name": "aat-smoke", "source": "./aat-smoke", "description": "F01.03 smoke" }
  ]
}
```

Prompt used for discovery, called `$PROMPT` below:

```
Without using tools: list the skills and subagent types available to you, names only.
```

## P0: `claude plugin validate`

| Case | Command | Exit | Summary |
|---|---|---|---|
| Validate | `claude plugin validate "$SCRATCH/aat-smoke"` | 0 | "Validation passed with warnings". One warning: no `author`. Provides `aat-smoke:android-select-architecture` and `aat-smoke:android-architect` |
| Validate, strict | `claude plugin validate --strict "$SCRATCH/aat-smoke"` | 1 | Same output, ends "Validation failed (--strict treats warnings as errors)". The author warning is the only warning that counts |
| Validate, broken frontmatter | `claude plugin validate "$SCRATCH/aat-smoke-broken"` | 0 | Same single author warning. The broken frontmatter was not reported |
| Validate, broken frontmatter, strict | `claude plugin validate --strict "$SCRATCH/aat-smoke-broken"` | 1 | Fails for the author warning only. The broken frontmatter was not reported |
| Validate, root layout | `claude plugin validate "$SCRATCH/aat-smoke-root"` | 0 | Same single author warning. Provides both assets under `aat-smoke-root:` |
| Validate marketplace | `claude plugin validate "$SCRATCH/mkt"` | 0 | Passed with two warnings: no marketplace description, no plugin author |

Every validate run also printed a "plugin directory checks" block. It says the
plugin directory refuses a submission without a README and a license, and
warns about a missing icon. The output states these checks do not change the
result unless `--profile directory` is passed. That profile was not run.

## P1: discovery with `--plugin-dir` (nested `.claude` paths)

| Case | Command | Exit | Summary |
|---|---|---|---|
| List | `claude --plugin-dir "$SCRATCH/aat-smoke" plugin list` | 0 | `aat-smoke@inline`, version 0.0.0, status loaded |
| Discovery | `claude -p "$PROMPT" --model haiku --plugin-dir "$SCRATCH/aat-smoke" --permission-mode plan --output-format json` | 0 | The answer lists `aat-smoke:android-select-architecture` and `aat-smoke:android-architect` |
| Control | `claude -p "$PROMPT" --model haiku --permission-mode plan --output-format json` | 0 | Neither name appears |

The control was run without `--plugin-dir`. It shows the names did not come
from user-level folders on this machine.

## P2: discovery with the default layout

| Case | Command | Exit | Summary |
|---|---|---|---|
| List | `claude --plugin-dir "$SCRATCH/aat-smoke-root" plugin list` | 0 | `aat-smoke-root@inline`, loaded |
| Discovery | `claude -p "$PROMPT" --model haiku --plugin-dir "$SCRATCH/aat-smoke-root" --permission-mode plan --output-format json` | 0 | Both assets appear as `aat-smoke-root:...` |

## P4: local marketplace

Run from `$SCRATCH/work`. The maintainer ran these because they write plugin
state under the user's Claude folder.

| Step | Command | Exit | Summary |
|---|---|---|---|
| Add | `claude plugin marketplace add "$SCRATCH/mkt" --scope local` | 0 | Added `aat-smoke-mkt`, declared in local settings |
| Install | `claude plugin install aat-smoke@aat-smoke-mkt -s local` | 0 | Installed, scope local |
| List | `claude plugin list` | 0 | `aat-smoke@aat-smoke-mkt`, version 0.0.0, read from the marketplace folder, scope local, enabled |
| Discovery | `claude -p "$PROMPT" --model haiku --permission-mode plan --output-format json` | 0 | The answer lists both assets |
| Uninstall | `claude plugin uninstall aat-smoke@aat-smoke-mkt -s local` | 0 | Uninstalled |
| Remove marketplace | `claude plugin marketplace remove aat-smoke-mkt` | 0 | Removed |
| List again | `claude plugin list` | 0 | No `aat-smoke` entry |

Leftovers after the P4 run:

- An empty versioned directory remained in the plugin cache under the user's
  Claude folder after uninstall. The maintainer removed it by hand.
- `.claude/settings.local.json` in the work directory remained, with empty
  `enabledPlugins` and `extraKnownMarketplaces`.

Uninstall is therefore not fully clean on 2.1.332. Check for both after
trying a plugin install.

## Limits of this evidence

- Discovery was judged from the text of a `haiku` answer, not from a
  structured listing. The `plugin list` output is structured, but it only shows
  that the plugin loaded, not which components it found. The component names
  in the validate output ("Provides") come from the validator.
- The skill and the agent were not invoked. Invocation belongs to F01.06 and
  F01.07.
- P3 was not run: whether the agent's `skills: android-select-architecture`
  preload resolves inside a plugin is unknown.
- The repository root was not used as the plugin root and no `.claude-plugin/`
  exists in this repository. Only copies were tested.
- Only version 2.1.332 was tested, on Linux.
- `--profile directory` and `claude plugin eval` were not run.
- Hooks, MCP servers and commands were not part of the test.
- This is "Exercised in Claude" for discovery of scratch copies only. Nothing
  here is "Verified in Android".

## Review and test record (F01.03, 2026-12-01)

### Earlier run (not this head)

- CodeRabbit CLI review of the committed changes against `beta`
  (`coderabbit review --committed --base beta`): no findings across the
  7 changed files.
- Unit tests (`scripts/test_validate_toolkit.py` and
  `scripts/test_check_claude_code.py`): 168 tests passed on Python 3.13.5 and
  on Python 3.11.18.
- `python scripts/validate_toolkit.py`: structural checks passed with 0
  warnings on both Python versions. This does not verify Claude discovery or
  Android builds.
- The error lines printed during the test run come from tests that expect
  the validator to fail.

### 2026-12-01, 5:24-5:27 PM IST, head `eb72056fe5f37714ca53ab872dca1514757a75d7`

Run from the repository root. Exit codes are from that run.

- `coderabbit review --committed --base beta --plain`: exit 0. 7 files
  reviewed. 1 minor finding, that this record did not include the commands
  and exit codes. That finding is addressed by this section. The review was
  not posted to the pull request.
- `python3.13 -m unittest scripts.test_validate_toolkit scripts.test_check_claude_code -v`:
  exit 0. Ran 174 tests, OK (155 in `scripts/test_validate_toolkit.py` and
  19 in `scripts/test_check_claude_code.py`).
- `python3.11 -m unittest scripts.test_validate_toolkit scripts.test_check_claude_code -v`:
  exit 0. Ran 174 tests, OK.
- `python3.13 scripts/validate_toolkit.py`: exit 0.
  `OK: structural checks passed, 0 warning(s), file set: git.`
- `python3.11 scripts/validate_toolkit.py`: exit 0. Same OK line.
- During each unittest run, four `ERROR [toolkit] .: git checkout cannot be
  audited from the index` / `FAILED: 1 structural error(s)` pairs print after
  `OK`. They are stdout from four passing tests that call
  `validate_toolkit.main` on a temporary fixture and assert exit 1. They are
  not a validation of this checkout. The two `validate_toolkit.py` commands
  above are the checkout validation.

Not run on this head: Claude Code discovery of this repository as a plugin
root, Android builds, `--profile directory`, `claude plugin eval`, and hooks,
MCP servers and commands. A `+build` version suffix such as `2.1.332+abc` is
still treated as untested (exit 1).
