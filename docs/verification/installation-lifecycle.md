# Installation lifecycle verification

Record for F01.11: install, repetition, removal, replacement and rollback by
the local plugin path, and the manual copy steps. Observed means a command was
run and its result was seen. Not run means nothing was done. No model was
called, so nothing here is "Exercised in Claude": `claude plugin list` shows
what the CLI lists and where it says the plugin is read from, not that a
session used it.

## Environment

- Claude Code 2.1.332, Linux, 3 December 2026, 19:59:05 to 19:59:55 IST.
- Old revision `db11ee5`, new revision `98b2569`, each a clean detached
  clone. The manifest `version` is `0.1.0-alpha.1` at both.
- Scope local only. `DISABLE_AUTOUPDATER=1` was set so that the CLI could not
  change during the run.
- `$T` is a new temporary directory, deleted at the end. Every case had its
  own workspace and its own `CLAUDE_CODE_PLUGIN_CACHE_DIR` under `$T`.
- The run was a maintainer script, in two phases. The control and the clean
  fixture ran first and the rest only after their isolation check passed. An
  earlier run of the first phase also passed; it was repeated because its
  leftovers listing was incomplete, and the repeat is what is recorded.

## Isolation

Compared before the run and after every recorded `claude plugin` command, by
path, type, mode, size and sha256: the real `~/.claude/plugins`,
`~/.claude/settings.json`, `~/.claude/settings.local.json`, the user git ignore
file and `~/.gitconfig`. Result: identical throughout both phases. The keys of
`~/.claude.json`, compared at the start and end of each phase, did not differ.

Modification times and other folders under `~/.claude` were not compared. This
supports `CLAUDE_CODE_PLUGIN_CACHE_DIR` with local scope keeping these
commands away from that state on this version; it does not prove that the
variable covers every state file. `claude plugin marketplace list`, run in the
clean case only, also listed marketplaces from claude.ai.

## Fixtures

Each fixture was a small Android shaped git repository that was never built.
The whole consumer, `.git` included, was compared by path, type, mode, size and
sha256 after install, after a second listing and after removal. Allowed
changes: `.claude/settings.local.json`, and `.claude/` itself when it did not
exist. The "second listing" is a new `claude plugin list` process; reloading
inside a session was not run.

| Case | Fixture | Result |
|---|---|---|
| control | Empty workspace, no plugin | Exit 0, plugin not listed |
| clean | No `.claude/` | All commands exit 0, no unexpected change |
| claude-md | Root `CLAUDE.md` and `.claude/CLAUDE.md` | Same; both files byte identical |
| settings | `.claude/settings.json`; `settings.local.json` with an unrelated key, another plugin entry and another marketplace entry | Same; `settings.json` byte identical; every existing entry kept |
| assets | Unrelated skill and agent | Same; both byte identical |
| app-spaces | Consumer path containing spaces | Same |
| clone-spaces | Toolkit clone path containing spaces | Same |

In every case after install, `claude plugin list --json` had one entry:
version `0.1.0-alpha.1`, scope local, enabled. The commands were:

```bash
claude plugin marketplace add <clone> --scope local
claude plugin install android-agent-toolkit@android-agent-toolkit --scope local
claude plugin list
claude plugin uninstall android-agent-toolkit@android-agent-toolkit --scope local
claude plugin marketplace remove android-agent-toolkit --scope local
```

In the settings case the other marketplace was an entry written into the
fixture's settings. It was not added with the CLI.

## Repetition

Run in the clean and settings cases. The second `marketplace add` exited 0
("already on disk"). The second `install` exited 0 ("already installed", "it
loads in place from" the clone). One marketplace entry for the toolkit and one
plugin entry remained.

## Removal and leftovers

`uninstall` and `marketplace remove --scope local` exited 0 in every case,
including with another marketplace entry present. The plugin was no longer
listed, `known_marketplaces.json` had no toolkit entry, and no application
file differed from the initial snapshot. Leftovers:

- `.claude/settings.local.json`, with empty `enabledPlugins` and
  `extraKnownMarketplaces`. In the settings case it kept the original entries,
  and is rewritten with different formatting, so it is not byte identical.
- Under the plugin cache directory: `installed_plugins.json`,
  `known_marketplaces.json`, an empty `marketplaces/`, and the whole cached
  copy (83 files, equal to the tracked files at `98b2569`) with `.orphaned_at`.

## Replacement and rollback

The skill's `SKILL.md` differs between the revisions, so its sha256 shows which
revision a folder holds. The prefix is `d2895c6a02fb` at `db11ee5` and
`c450b41a8841` at `98b2569`. Consumer comparisons found no unexpected change,
and both `CLAUDE.md` files stayed byte identical.

| Case | Steps | Read from | Clone | Cache | Recorded commit |
|---|---|---|---|---|---|
| U1 | Install old; move the clone to new; no command | The clone | New | Old | Old |
| U2 | Install old; move the clone to new; `marketplace update`; `plugin update --scope local` | The clone | New | Old | Old |
| U3 | Install old; uninstall; marketplace remove; add a new clone; install | The new clone | New | New | New |
| U4 | U3 in reverse, continuing from it | The old clone | Old | Old | Old |

Findings:

- U1: moving the clone changes the folder that the CLI says it reads, with no
  command. The cache copy and the commit in `installed_plugins.json` stay old.
- U2: both commands exited 0. `plugin update` said "is read from its folder
  [...] nothing to update. Edits there take effect at the next session start or
  /reload-plugins" and "already at the latest version (0.1.0-alpha.1)". The
  cache and recorded commit stayed old. Since the versions are equal, a
  changed version was not tested. `marketplace update` has no `--scope`
  option in this version's help.
- U3 and U4: every command exited 0, and the folder, cache and recorded commit
  agreed, although the version and so the cache path did not change.
- `plugin details`, run in U1 and U2, again listed Skills (1) and Agents (0).
  See the unexplained disagreement in
  [plugin-distribution.md](plugin-distribution.md).

## Manual copy

`scripts/test_installation_docs.py` runs the Bash blocks extracted from
[../installation.md](../installation.md) against temporary directories.
19 tests pass on Python 3.13 and on 3.11, on Linux with GNU `cp`. They cover
the fixtures above, a second copy, only one destination present, dangling and
live links, paths with spaces, removal keeping siblings, and removal followed
by a newer copy. Empty `.claude/` folders that the copy created stay after
removal.

Findings, all fixed in the documented blocks:

1. `[ -e ]` is false for a dangling link, so the copy block did not refuse
   one. With GNU `cp` a dangling agent link left a partial install (the skill
   was copied and the agent was not). With `POSIXLY_CORRECT=1`, `cp` wrote
   through a dangling link. The block now also tests `[ -L ]`.
2. The Bash removal block relied on `$APP` from an earlier block. In a new
   shell it would have addressed `/.claude/...`. It now sets `APP`.

The PowerShell blocks were not run, and how their `Test-Path` check treats a
dangling link was not checked.

## Not run

- Any session or model call: discovery, invocation, `/reload-plugins`.
- User and project scope; a remote marketplace; interactive `/plugin`.
- Other Claude Code versions, macOS, Windows, PowerShell.
- An update between different manifest versions.
- Deleting the clone while the plugin is installed.
- `marketplace remove` without `--scope`, or with the marketplace declared in
  several scopes.
- The cleanup of orphaned cache copies.
- A real Android application, Gradle, or manual-copy discovery.
