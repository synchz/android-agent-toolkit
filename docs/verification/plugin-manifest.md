# Plugin manifest check

This records a check that the root plugin manifest,
`.claude-plugin/plugin.json`, passes `claude plugin validate --strict`. It also
records a failure with a root `CLAUDE.md`, the fix, and a check that the
model reports the maintainer instructions as loaded. The checks were run on
the repository itself, not on a copy.

## Environment

| Item | Value |
|---|---|
| Operating system | Linux |
| Claude Code | 2.1.332 |
| Date | 2 December 2026 |
| Times | IST, as printed in the logs |
| Working directory | The repository root (top of the git work tree), written as `<repo>`. The absolute path is shortened |
| Revision | Runs are at four revisions. `d085702` (`d08570284ffeb87f27c4a66d1ad7180162fbf5bb`) is the docs commit that describes the manifest and the `.claude/CLAUDE.md` location; it holds the before and after runs, and the after run had a clean tree. `df176e6` (`df176e6083a581a78a797126f707614faae73008`) is the fix commit that requires skills and agents in the plugin manifest; it holds the run in "Run at df176e6", with a clean tree. A third run is at `f6a27c4` (`f6a27c47432d08e9e2f2683b2373dbb8018ffba5`), recorded in "Run at f6a27c4"; the commit recording it changes only this file. A fourth run is at `47d3b9b` (`47d3b9b1e84115acd4a16ac9b67c3772ec18ec99`), recorded in "Run at 47d3b9b"; the commit recording it changes only this file. The commit that added the manifest is `489f0cc` |

## Command

Run from `<repo>`:

```
claude plugin validate . --strict
```

| Run | Command | Exit | Time (IST) |
|---|---|---|---|
| Before | `claude plugin validate . --strict`, with an untracked copy of `.claude/CLAUDE.md` at `./CLAUDE.md` | 1 | 01:06:02 |
| After | `claude plugin validate . --strict` | 0 | 01:06:03 |
| Load check | `claude -p ...`, see "CLAUDE.md warning" | 0 | 01:06:18 |
| At df176e6 | `claude plugin validate . --strict` | 0 | 01:21:38 |
| At f6a27c4 | `claude plugin validate . --strict` | 0 | 01:36:40 |
| At 47d3b9b | `claude plugin validate . --strict` | 0 | 01:44:31 |

The "before" run reproduces the earlier layout, in which `CLAUDE.md` sat at
the plugin root.

## Result

**Observed:** exit code 0 at 01:06:03 IST, with `Validation passed`. The full
output of that run, verbatim:

```text
cwd: <repo>
time: 2026-12-02 01:06:03 IST
claude --version: 2.1.332 (Claude Code)
HEAD: d08570284ffeb87f27c4a66d1ad7180162fbf5bb; git status --short: []
$ claude plugin validate . --strict
Validating plugin manifest: <repo>/.claude-plugin/plugin.json

Provides:

  ❯ skills: android-agent-toolkit:android-select-architecture
  ❯ agents: android-agent-toolkit:android-architect

Hosts not read for: skills (1)

Plugin directory checks for <repo>. The plugin directory is the catalog that plugins are submitted to; this is a subset of what it runs.

⚠ Found 1 plugin directory warning:

  ❯ .claude-plugin/plugin.json icon: No icon (ICON_MISSING). No icon found in the plugin. The validator looked for `icon` in plugin.json and for a file at .claude-plugin/icon.png or .svg, assets/icon.png or .svg, or a similar path.
    Fix: Add a square PNG to the plugin folder at .claude-plugin/icon.png, or set `icon` in plugin.json to the path of a square PNG or JPEG in the plugin: 512 to 2048 px on each side, under 2 MB. SVG and WebP are not accepted. That file may become the listing icon only once: the first time the plugin is saved or submitted in the developer portal. Adding or changing it later does not change the icon.

These plugin directory checks do not change the result below.

The directory also runs a safety scan and a policy review that this command does not.

ℹ Advice (does not change the verdict):

  ❯ <repo>/README.md: This README has no line that installs "android-agent-toolkit" from a marketplace. Add the install line, which works in one step on Claude Code 2.1.275 or later. Validate the folder that holds its marketplace.json to have <owner>/<repo> filled in, and the name its marketplace lists it under.
      /plugin install android-agent-toolkit --marketplace <owner>/<repo>

✔ Validation passed
exit code: 0
```

The plugin directory checks print a missing-icon warning (`ICON_MISSING`) and
a README advice line. The output says neither changes the result. No icon is
added: a local install does not need one, and listing icons are out of scope
here.

### Run at df176e6

The same command was run from `<repo>` at revision `df176e6`, with a clean
tree, and exited 0 at 01:21:38 IST. The full output of that run, verbatim:

```text
cwd: <repo>
time: 2026-12-02 01:21:38 IST
claude --version: 2.1.332 (Claude Code)
HEAD: df176e6083a581a78a797126f707614faae73008; git status --short: []
$ claude plugin validate . --strict
Validating plugin manifest: <repo>/.claude-plugin/plugin.json

Provides:

  ❯ skills: android-agent-toolkit:android-select-architecture
  ❯ agents: android-agent-toolkit:android-architect

Hosts not read for: skills (1)

Plugin directory checks for <repo>. The plugin directory is the catalog that plugins are submitted to; this is a subset of what it runs.

⚠ Found 1 plugin directory warning:

  ❯ .claude-plugin/plugin.json icon: No icon (ICON_MISSING). No icon found in the plugin. The validator looked for `icon` in plugin.json and for a file at .claude-plugin/icon.png or .svg, assets/icon.png or .svg, or a similar path.
    Fix: Add a square PNG to the plugin folder at .claude-plugin/icon.png, or set `icon` in plugin.json to the path of a square PNG or JPEG in the plugin: 512 to 2048 px on each side, under 2 MB. SVG and WebP are not accepted. That file may become the listing icon only once: the first time the plugin is saved or submitted in the developer portal. Adding or changing it later does not change the icon.

These plugin directory checks do not change the result below.

The directory also runs a safety scan and a policy review that this command does not.

ℹ Advice (does not change the verdict):

  ❯ <repo>/README.md: This README has no line that installs "android-agent-toolkit" from a marketplace. Add the install line, which works in one step on Claude Code 2.1.275 or later. Validate the folder that holds its marketplace.json to have <owner>/<repo> filled in, and the name its marketplace lists it under.
      /plugin install android-agent-toolkit --marketplace <owner>/<repo>

✔ Validation passed
exit code: 0
```

### Run at f6a27c4

The same command was run from `<repo>` at revision `f6a27c4`, the docs commit
that tightens this record. The validator change it builds on, `a125b0b`,
rejects null bytes, duplicate keys and NaN in the plugin manifest. The tree was
clean, and the command exited 0 at 01:36:40 IST. The full output of that run,
verbatim:

```text
cwd: <repo>
time: 2026-12-02 01:36:40 IST
claude --version: 2.1.332 (Claude Code)
HEAD: f6a27c47432d08e9e2f2683b2373dbb8018ffba5; git status --short: []
$ claude plugin validate . --strict
Validating plugin manifest: <repo>/.claude-plugin/plugin.json

Provides:

  ❯ skills: android-agent-toolkit:android-select-architecture
  ❯ agents: android-agent-toolkit:android-architect

Hosts not read for: skills (1)

Plugin directory checks for <repo>. The plugin directory is the catalog that plugins are submitted to; this is a subset of what it runs.

⚠ Found 1 plugin directory warning:

  ❯ .claude-plugin/plugin.json icon: No icon (ICON_MISSING). No icon found in the plugin. The validator looked for `icon` in plugin.json and for a file at .claude-plugin/icon.png or .svg, assets/icon.png or .svg, or a similar path.
    Fix: Add a square PNG to the plugin folder at .claude-plugin/icon.png, or set `icon` in plugin.json to the path of a square PNG or JPEG in the plugin: 512 to 2048 px on each side, under 2 MB. SVG and WebP are not accepted. That file may become the listing icon only once: the first time the plugin is saved or submitted in the developer portal. Adding or changing it later does not change the icon.

These plugin directory checks do not change the result below.

The directory also runs a safety scan and a policy review that this command does not.

ℹ Advice (does not change the verdict):

  ❯ <repo>/README.md: This README has no line that installs "android-agent-toolkit" from a marketplace. Add the install line, which works in one step on Claude Code 2.1.275 or later. Validate the folder that holds its marketplace.json to have <owner>/<repo> filled in, and the name its marketplace lists it under.
      /plugin install android-agent-toolkit --marketplace <owner>/<repo>

✔ Validation passed
exit code: 0
```

### Run at 47d3b9b

The same command was run from `<repo>` at revision `47d3b9b` (`47d3b9b1e84115acd4a16ac9b67c3772ec18ec99`), the validator fix that handles lone surrogates in manifest keys and matches the full plugin name. The tree was clean. It exited 0 at 01:44:31 IST. The full output of that run, verbatim:

```text
cwd: <repo>
time: 2026-12-02 01:44:31 IST
claude --version: 2.1.332 (Claude Code)
HEAD: 47d3b9b1e84115acd4a16ac9b67c3772ec18ec99; git status --short: []
$ claude plugin validate . --strict
Validating plugin manifest: <repo>/.claude-plugin/plugin.json

Provides:

  ❯ skills: android-agent-toolkit:android-select-architecture
  ❯ agents: android-agent-toolkit:android-architect

Hosts not read for: skills (1)

Plugin directory checks for <repo>. The plugin directory is the catalog that plugins are submitted to; this is a subset of what it runs.

⚠ Found 1 plugin directory warning:

  ❯ .claude-plugin/plugin.json icon: No icon (ICON_MISSING). No icon found in the plugin. The validator looked for `icon` in plugin.json and for a file at .claude-plugin/icon.png or .svg, assets/icon.png or .svg, or a similar path.
    Fix: Add a square PNG to the plugin folder at .claude-plugin/icon.png, or set `icon` in plugin.json to the path of a square PNG or JPEG in the plugin: 512 to 2048 px on each side, under 2 MB. SVG and WebP are not accepted. That file may become the listing icon only once: the first time the plugin is saved or submitted in the developer portal. Adding or changing it later does not change the icon.

These plugin directory checks do not change the result below.

The directory also runs a safety scan and a policy review that this command does not.

ℹ Advice (does not change the verdict):

  ❯ <repo>/README.md: This README has no line that installs "android-agent-toolkit" from a marketplace. Add the install line, which works in one step on Claude Code 2.1.275 or later. Validate the folder that holds its marketplace.json to have <owner>/<repo> filled in, and the name its marketplace lists it under.
      /plugin install android-agent-toolkit --marketplace <owner>/<repo>

✔ Validation passed
exit code: 0
```

## CLAUDE.md warning

**Observed:** with a root `CLAUDE.md` present, the same command exited 1 at
01:06:02 IST. The warning line, verbatim:

```text
  ❯ root: CLAUDE.md at the plugin root is not loaded as project context. To ship context with your plugin, use a skill (skills/<name>/SKILL.md) instead.
...
✘ Validation failed (--strict treats warnings as errors)
exit code: 1
```

**Resolution:** the maintainer instructions moved unchanged to
`.claude/CLAUDE.md`. Only the relative link targets and the Layout section
changed. The validator now rejects a root `CLAUDE.md`.

**Documented:** the memory documentation
(https://code.claude.com/docs/en/memory) lists `./.claude/CLAUDE.md` as
project instructions.

**Load check:** run from `<repo>` at 01:06:18 IST, after the move, with no root
`CLAUDE.md`:

```
claude -p --model haiku --tools "" -- 'Do not use any tools. For each CLAUDE.md memory file loaded into this session, give its path and its first Markdown heading, one per line, and nothing else. If none were loaded, reply NONE.'
```

Output, exit 0:

```text
<repo>/.claude/CLAUDE.md
# Maintaining android-agent-toolkit
```

**Observed:** the model reported the expected path and heading. That is
evidence consistent with the maintainer instructions being loaded. It is not
an independent enumeration of the loaded memory files and not proof that every
instruction is followed.

## Validation

The full test and validator run is recorded in the pull request.

## What this does not show

- That Claude Code discovers or invokes the skill or agent through the plugin.
- That a plugin install works; installation steps are not written.
- That any generated Android project builds or runs.
- That the skill can be used by its short name. The validator lists the skill
  and agent as `android-agent-toolkit:android-select-architecture` and
  `android-agent-toolkit:android-architect` (the Provides lines), so plugin
  skill names are namespaced.
