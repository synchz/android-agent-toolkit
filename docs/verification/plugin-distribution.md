# Plugin distribution verification

Record for F01.05, the local marketplace install of the repository-root
plugin. Evidence words: Observed means a command was run and its result was
seen. Documented means the Claude Code documentation says so. Not run means
nothing was done.

## Environment

- Claude Code 2.1.332, Linux, 2 December 2026 (IST).
- Toolkit revision `db11ee5`, the commit "feat: add a local marketplace for
  the repository-root plugin". Every run below used that revision. The
  consumer install and the package audit below were run at `db11ee5` only.
  Later revisions of this branch were not installed or package-audited.
  `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` have
  not changed since `db11ee5`.

## Layout chosen

`.claude-plugin/marketplace.json` at the repository root, verbatim:

```json
{
  "name": "android-agent-toolkit",
  "description": "Local marketplace for the android-agent-toolkit plugin at the root of this repository.",
  "owner": { "name": "synchz" },
  "plugins": [
    {
      "name": "android-agent-toolkit",
      "source": "./",
      "description": "Claude Code skills and agents that help an Android developer take a new Kotlin/Compose project from architecture choices to implemented, checked features."
    }
  ]
}
```

`source` is `./` because the plugin is the repository root. Documented: a
relative source resolves from the marketplace root, the directory containing
`.claude-plugin/`, and `"./"` is a plugin at the marketplace root
(plugin-marketplaces and plugins/marketplace-reference pages, read
2026-12-02).

## Strict validate

Observed, at 2026-12-02 02:29:27 IST, from `<repo>` with a clean tree:

| Command | Exit | Time (IST) |
|---|---|---|
| `claude plugin validate . --strict` | 0 | 02:29:27 |
| `claude plugin validate .claude-plugin/plugin.json --strict` | 0 | 02:29:27 |

Full output of the first command:

```text
Validating marketplace manifest: <repo>/.claude-plugin/marketplace.json

Provides:

  ❯ skills: android-agent-toolkit:android-select-architecture
  ❯ agents: android-agent-toolkit:android-architect

Hosts not read for: skills (1)

Plugin directory checks for <repo>. The plugin directory is the catalog that plugins are submitted to; this is a subset of what it runs.

⚠ Found 1 plugin directory warning:

  ❯ .claude-plugin/plugin.json icon: No icon (ICON_MISSING). No icon found in the plugin. The validator looked for `icon` in plugin.json and for a file at .claude-plugin/icon.png or .svg, assets/icon.png or .svg, or a similar path.
    Fix: Add a square PNG to the plugin folder at .claude-plugin/icon.png, or set `icon` in plugin.json to the path of a square PNG or JPEG in the plugin: 512 to 2048 px on each side, under 2 MB. SVG and WebP are not accepted. That file may become the listing icon only once: the first time the plugin is saved or submitted in the developer portal. Adding or changing it later does not change the icon.

About these checks:

  ❯ This folder also holds a marketplace manifest. The plugin directory treats such a folder as a plugin, so these checks cover only the plugin in this folder. To check another plugin that the marketplace lists, run validate on that plugin's folder.

These plugin directory checks do not change the result below.

The directory also runs a safety scan and a policy review that this command does not.

ℹ Advice (does not change the verdict):

  ❯ <repo>/README.md: This README has no line that installs "android-agent-toolkit" from a marketplace. Add the install line, which works in one step on Claude Code 2.1.275 or later.
      /plugin install android-agent-toolkit --marketplace synchz/android-agent-toolkit

✔ Validation passed
```

The `plugin.json` run printed "Validating plugin manifest", listed the same
skill and agent, gave the same icon warning and exited 0. The advice to add
an install line to the README was not acted on, because that command was not
run.

## Clean consumer install and discovery

Isolation. Every run set `CLAUDE_CODE_PLUGIN_CACHE_DIR=$T/plugins`
(Documented on https://code.claude.com/docs/en/env-vars: it overrides the
plugins root, and the marketplaces and plugin cache live under it). Every
run used local scope in a new, empty directory `$APP` under `$T`. The user's
own Claude `settings.json` was unchanged after each run. In the real user
plugins folder, the only change seen during run 2 was the modification time
of one file under `synced/`. That file is not plugin install state and may
come from other sessions.

`$PROMPT` is the same prompt as in the F01.03 smoke test, used in the
control and in both runs:

```
Without using tools: list the skills and subagent types available to you, names only.
```
The model's answers are not reproduced here. This record states only
whether each name was present.

`claude -p "$PROMPT" --model haiku --permission-mode plan --output-format
json` is written below as `claude -p`.

Model clarification: `haiku` is the requested model. The serving model can
differ from the requested one; the `modelUsage` of these runs named only
`claude-sonnet-5-5`.

### Control, no plugin

| Step | Command | Exit | Summary |
|---|---|---|---|
| Discovery | `claude -p` | 0 | Neither namespaced name present |

Each run had its own control, and neither control found a plain name either.

### Run 1, marketplace added from the working copy `<repo>`

02:28:01 to 02:28:10 IST.

| Step | Command | Exit | Summary |
|---|---|---|---|
| Add marketplace | `claude plugin marketplace add <repo> --scope local` | 0 | "Successfully added marketplace: android-agent-toolkit (declared in local settings)" |
| Install | `claude plugin install android-agent-toolkit@android-agent-toolkit --scope local` | 0 | Installed, "(scope: local)" |
| List | `claude plugin list` | 0 | `android-agent-toolkit@android-agent-toolkit`, version 0.1.0-alpha.1, "Read from: <repo>", scope local, enabled |
| Details | `claude plugin details android-agent-toolkit` | 0 | Skills (1) `android-select-architecture`; Agents (0) |
| Discovery | `claude -p` | 0 | `android-agent-toolkit:android-select-architecture` present; `android-agent-toolkit:android-architect` present; plain names absent as separate entries |
| Uninstall | `claude plugin uninstall android-agent-toolkit@android-agent-toolkit --scope local` | 0 | "Successfully uninstalled plugin: android-agent-toolkit (scope: local)" |
| Remove marketplace | `claude plugin marketplace remove android-agent-toolkit` | 0 | "Successfully removed marketplace: android-agent-toolkit" |
| List | `claude plugin list` | 0 | No `android-agent-toolkit` entry |

### Run 2, marketplace added from a fresh clone

02:28:48 to 02:28:58 IST. `git clone` of `db11ee5` into `$T/toolkit`, then
the marketplace added from that clone. The commands, and so the steps, are
the same as run 1 and every exit was 0.

| Step | Command | Exit | Summary |
|---|---|---|---|
| Add marketplace | `claude plugin marketplace add $T/toolkit --scope local` | 0 | Added |
| Install | `claude plugin install android-agent-toolkit@android-agent-toolkit --scope local` | 0 | Installed, scope local |
| List | `claude plugin list` | 0 | Same entry as run 1, "Read from: $T/toolkit" |
| Details | `claude plugin details android-agent-toolkit` | 0 | Skills (1); Agents (0) |
| Discovery | `claude -p` | 0 | Both namespaced names present; plain names absent |
| Uninstall | `claude plugin uninstall android-agent-toolkit@android-agent-toolkit --scope local` | 0 | "Successfully uninstalled plugin: android-agent-toolkit (scope: local)" |
| Remove marketplace | `claude plugin marketplace remove android-agent-toolkit` | 0 | "Successfully removed marketplace: android-agent-toolkit" |
| List | `claude plugin list` | 0 | No `android-agent-toolkit` entry |

The temporary directories were deleted after each run.

## Package content audit

Observed, in the cache copy at
`$T/plugins/cache/android-agent-toolkit/android-agent-toolkit/0.1.0-alpha.1/`:

- Run 1 (working copy): 37 files. These are the 29 tracked files plus 8
  untracked, git-ignored `scripts/__pycache__/*.pyc` files from the working
  copy. No `.git` directory.
- Run 2 (fresh clone): exactly the 29 tracked files, none missing and none
  extra. No `.git` directory.

The 29 tracked files at `db11ee5`:

- `.claude-plugin/`: `marketplace.json`, `plugin.json`
- `.claude/`: `CLAUDE.md`, `agents/android-architect.md`,
  `skills/android-select-architecture/SKILL.md`,
  `skills/android-select-architecture/references/clean-architecture.md`
- repository root: `.gitattributes`, `.gitignore`, `CONTRIBUTING.md`,
  `LICENSE`, `NOTICE`, `README.md`
- `docs/`: `architecture.md`, `compatibility.md`, `installation.md`,
  `references.md`, `repository-boundaries.md`, `status.md`,
  `decisions/001-toolkit-and-consumer-separation.md`
- `docs/verification/`: `bootstrap.md`, `plugin-loading-smoke.md`,
  `plugin-manifest.md`, `repository-boundaries.md`,
  `smoke-test-architecture.md`
- `scripts/`: `check_claude_code.py`, `test_check_claude_code.py`,
  `test_validate_toolkit.py`, `validate_toolkit.py`
- `templates/`: `consumer-claude-guidance.md`

Loading. Documented (https://code.claude.com/docs/en/plugins/loading, read
2026-12-02): a relative-path plugin in a marketplace added from a local path
loads in place from the source, and every other marketplace plugin is copied
to `cache/<marketplace>/<plugin>/<version>/`. Observed: `plugin list` shows
"Read from" pointing at the source directory, which matches in-place
loading, and a copy was also written to the cache.

Conclusion for consumers: add the marketplace from a clean clone, because a
working copy with untracked or ignored files has them copied into the cache
too.

## Details and discovery disagree

Observed, in both runs: `claude plugin details android-agent-toolkit` shows
Agents (0), while the discovery run named
`android-agent-toolkit:android-architect`. This is unexplained and was not
investigated further.

## Removal and leftovers

Observed, after uninstall and marketplace removal in both runs:

- `plugin list` no longer showed the plugin.
- The full cached copy stayed, with an `.orphaned_at` marker file.
- `$APP/.claude/settings.local.json` stayed, with empty `enabledPlugins` and
  `extraKnownMarketplaces` objects.

Documented: on uninstall or update, Claude Code writes `.orphaned_at` into
the previous version directory and removes it in a background cleanup 14
days later. The sweep runs only while `installed_plugins.json` records at
least one install. Deleting the clone while the plugin was installed was
not run.

## Not run

- Remote GitHub marketplace (`owner/repo`).
- Interactive `/plugin` commands.
- `claude plugin update`.
- Invocation of the skill and agent (F01.06, F01.07).
- Case P3, agent preload.
- Other Claude Code versions.
- Windows and macOS.
- Project and user scope.

## Tests

The full test and validator run is recorded in the pull request.
