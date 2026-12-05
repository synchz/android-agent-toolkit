# Security boundaries

What the toolkit does and does not protect against. Each point links to the
page or record that states it. This page adds no new guarantees.

## The architect agent is read-only by allowlist, not by isolation

The `android-architect` agent's `tools` field allows only `Read`, `Glob` and
`Grep`. The toolkit validator refuses write, shell and network tools for it
unless a reason is written into `AGENT_TOOL_EXCEPTIONS`. In the recorded runs
no application file changed. The allowlist is the boundary; it is not an
isolation layer, and it does not control what the main Claude session does.
See
[architecture.md](architecture.md) and
[verification/agent-architect-readonly.md](verification/agent-architect-readonly.md).

The skill runs in your main Claude Code session, with the permissions that
session has. Review the changes it proposes.

## What the validator enforces, and what it cannot

`scripts/validate_toolkit.py` checks the publishable file set for private-only
paths (personal settings, `CLAUDE.local.md`, env files, keystores, keys),
likely secrets (heuristic patterns), author-machine paths, symbolic links,
submodules and relative links that leave the repository, and it checks that
the files a consumer copies hold nothing else. Findings print a fingerprint,
never the secret value or link target.

It cannot detect confidential prose, secret formats it does not know, secrets
in git history or files outside the repository, and it says nothing about
whether Claude Code follows the instructions. See the list under "It cannot
check" in [architecture.md](architecture.md) and the rules in
[validator-rules.md](validator-rules.md).

## Continuous integration

The workflow has `contents: read` permission, uses no repository secrets,
including on pull requests from forks, does not keep the checkout token and
pins each action to a commit. It starts no Claude Code session. See
[ci.md](ci.md).

## Live smoke runner

`scripts/live_smoke.py` starts no `claude` process without `--live` and
refuses to run when the `CI` environment variable is set. It has no
permission bypass option and passes no extra argument to `claude`. The
evidence a live run writes is redacted and stays private; a public record
may hold a summary and the sha256 of each file, not the files. See [ci.md](ci.md) and
[repository-boundaries.md](repository-boundaries.md).

## Installation

- The manual copy and removal blocks refuse a `.claude`, `.claude/skills` or
  `.claude/agents` that is a symbolic link, junction or other reparse point,
  because writing through one could change files outside your app. See
  [installation.md](installation.md), "Before you copy".
- A local plugin install records the marketplace and plugin in
  `.claude/settings.local.json` in your app. That file is personal and is not
  committed.
- After removal, Claude Code keeps an orphaned copy of the plugin in its
  plugin cache until it cleans it up. Delete it by hand if you need it gone.
  See [installation.md](installation.md).
- A plugin install from a working copy also copies untracked and ignored
  files into the cache. Install from a clean clone. See
  [verification/plugin-distribution.md](verification/plugin-distribution.md).

## Private material and credentials

Planning, personal settings, session transcripts and credentials never enter
this repository; see [repository-boundaries.md](repository-boundaries.md). If
a credential is ever committed, treat it as compromised: revoke and rotate it
first. Removing it from history is not a remedy, and this repository does not
rewrite history.
