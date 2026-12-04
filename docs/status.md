# Status

Last updated: 3 December 2026

**Toolkit implemented; Android generation not yet verified.**

## Evidence levels

| Asset | Structurally valid | Exercised in Claude | Verified in Android |
|---|---|---|---|
| `android-select-architecture` skill | Yes | Invoked through the local plugin in three temporary workspaces, stopped at the decision; see [verification/skill-architecture-selection.md](verification/skill-architecture-selection.md) | No |
| `android-architect` agent | Yes: toolkit validator requires read-only tools | Invoked through the local plugin in three temporary workspaces, read-only, no application file changed in the tested workspaces; see [verification/agent-architect-readonly.md](verification/agent-architect-readonly.md) | No |
| Manual installation steps | Bash copy and removal blocks tested against temporary directories in `scripts/test_installation_docs.py`, failure paths included; PowerShell text checked, not run | Not carried out | Not carried out |
| `validate_toolkit.py` | Fixture tests pass (structural and boundary); stable rule IDs and JSON output, see [verification/structural-validator.md](verification/structural-validator.md) and [validator-rules.md](validator-rules.md) | Not applicable | Not applicable |
| Command line (`scripts/aat.py`) | Fixture tests in `scripts/test_aat.py`; stub `claude` only, see [cli.md](cli.md) | Not applicable | Not applicable |
| JSON output schemas (`schemas/`) | Contract tests in `scripts/test_schemas.py`, see [schemas.md](schemas.md) | Not applicable | Not applicable |
| Test suite and CI (`.github/workflows/ci.yml`) | One suite command, run locally on Python 3.11 and 3.13; no GitHub Actions run recorded yet, see [ci.md](ci.md) | Not applicable | Not applicable |
| Plugin manifest (`.claude-plugin/plugin.json`) and local marketplace (`.claude-plugin/marketplace.json`) | Yes: toolkit validator and `claude plugin validate . --strict` exit 0 from the repository root, see [verification/plugin-manifest.md](verification/plugin-manifest.md) | No invocation | Not applicable |
| Local plugin install (clean consumer workspace) | Not applicable | Discovery only, Claude Code 2.1.332, clean workspace; no invocation | No |
| Local plugin install, removal, replacement and rollback | Documented blocks tested with a stub `claude` in `scripts/test_installation_docs.py` | No: CLI listing only, Claude Code 2.1.332, Linux, local scope, no session; see [verification/installation-lifecycle.md](verification/installation-lifecycle.md) | No |
| Plugin loading (scratch copies, not this repository) | Not applicable | Discovery only, Claude Code 2.1.332; no invocation | Not applicable |

- **Structurally valid** means `scripts/validate_toolkit.py` exits 0. It says
  nothing about whether the instructions work.
- **Exercised in Claude** means a real Claude Code session listed and invoked
  the asset. Two earlier attempts, one in each verification pass, could not
  run because the command-line sign-in had expired. The skill was invoked on
  2 December 2026 (see
  [verification/skill-architecture-selection.md](verification/skill-architecture-selection.md)).
  The agent was invoked on 2 December 2026 (see
  [verification/agent-architect-readonly.md](verification/agent-architect-readonly.md)).
- **Verified in Android** means a consumer project produced with the asset
  built and ran with recorded results. No consumer project exists yet.

The suite command, which includes `scripts.test_installation_docs`, is:

```
python -m unittest scripts.test_validate_toolkit scripts.test_check_claude_code scripts.test_aat scripts.test_schemas scripts.test_installation_docs scripts.test_live_smoke
```

CI and the other local checks are in [ci.md](ci.md).

Commands, exit codes and environment are in
[verification/bootstrap.md](verification/bootstrap.md). The boundary audit is
recorded in
[verification/repository-boundaries.md](verification/repository-boundaries.md).

Plugin loading was tried on 1 December 2026 with copies of the assets in a
scratch directory, not with this repository. A model's answer named the skill
and agent when they were loaded as a plugin; neither was invoked. Commands and
limits are in
[verification/plugin-loading-smoke.md](verification/plugin-loading-smoke.md).
Compatibility findings and the packaging recommendation are in
[compatibility.md](compatibility.md).

## Pending checks

1. **Blocked on sign-in.** Run `claude`, enter `/login`, complete the browser
   sign-in and exit. `claude -p "Reply with the word ready"` must then exit 0.
2. The planning-only smoke test in
   [verification/smoke-test-architecture.md](verification/smoke-test-architecture.md),
   from a fresh session in this repository. It covers discovery, the skill up
   to a decision, delegation to the agent with its preloaded skill and output
   contract, and a case that should not get five modules. It generates no
   Android code.
3. Install the toolkit in a real Android consumer repository, by the local
   plugin path or by manual copy, following [installation.md](installation.md),
   and check discovery there. Local plugin discovery in an empty workspace has
   been observed. Manual-copy discovery has not been run, and neither has
   discovery in a real Android app.
4. A full run of the skill in the consumer repository, with Gradle results.

## Open decisions

- Location, name and base package of the sample app repository.

Decided: Apache-2.0 license, copyright synchz; public repository under the
synchz GitHub account, default branch `main`, integration branch `beta`.

## Next action

Use the toolkit in a separate sample repository: create it outside this
folder, install the architecture skill and architect agent, run the skill for
the app's first feature, build it, and record both the toolkit revision and
the sample revision. Only after that can the architecture capability be
called verified.

## Not started

Feature, persistence, unit-testing, UI-testing, device-verification, security
and release capabilities; installer; hooks. A remote marketplace install is
not started either. The local-clone plugin install is written up in
[installation.md](installation.md). Observed in a clean workspace on Claude
Code 2.1.332: both namespaced names were discovered, with no invocation
(see
[verification/plugin-distribution.md](verification/plugin-distribution.md)).
