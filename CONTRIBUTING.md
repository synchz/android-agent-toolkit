# Contributing

This repository holds reusable Claude Code assets for Android development:
skills, agents, a validator and documentation. Contributions are welcome as
pull requests. Read [docs/repository-boundaries.md](docs/repository-boundaries.md)
first to see what belongs here, and [.claude/CLAUDE.md](.claude/CLAUDE.md)
for the rules on writing reusable assets.

Setup, the test commands and a first task for a new contributor are in
[docs/development.md](docs/development.md); start with its "First task"
section.

## Git Branching and Release Strategy

### Branches
- `main`: Stable, public, release-ready code. Protected.
- `beta`: Integration branch for ongoing development. Protected.
- `feature/<issue>-<slug>`: New features, branched from `beta`.
- `fix/<issue>-<slug>`: Normal bug fixes, branched from `beta`.
- `release/<version>`: Temporary release stabilization branch, created from `beta`.
- `hotfix/<issue>-<slug>`: Urgent production fixes, branched from `main`.

Planned roadmap features use `feat/epic-<N>-f<NN>-<MM>-<slug>` branches from
`beta` instead of `feature/<issue>-<slug>`, as described in
[.claude/CLAUDE.md](.claude/CLAUDE.md).

### Merge Rules
1. Never commit directly to `main` or `beta`.
2. All changes must go through pull requests.
3. Feature and normal fix branches merge into `beta`.
4. Release branches receive only release-blocking fixes.
5. Once validated, merge `release/<version>` into `main`.
6. Tag the resulting stable commit on `main`.
7. Merge the release branch back into `beta` to preserve release fixes.
8. Hotfixes merge into `main` and must also be propagated to `beta`.

### Mandatory Code Review
Every pull request requires:
- A documented code and architecture review before merging.
- Review of correctness, architecture, security, maintainability and regression risks.
- All critical and high-severity findings resolved.
- Relevant tests and CI checks passing.
- A documented review verdict attached to the PR.

The maintainer must review the findings and explicitly approve the merge. No self-merging without completing these requirements.

### Versioning and Releases
Follow Semantic Versioning `MAJOR.MINOR.PATCH`:
- MAJOR: Breaking public interfaces or contracts.
- MINOR: Backward-compatible capabilities.
- PATCH: Backward-compatible bug fixes.

Examples: `v0.1.0-alpha.1`, `v0.1.0-beta.1`, `v0.1.0`, `v0.1.1`, `v0.2.0`, `v1.0.0`.

Pre-release tags may be created from validated commits on `beta`. Stable release tags must point to commits on `main`. Every release must include release notes, verification evidence and an inspected release artifact.

### Initial Branch Setup
- Create `main` from the current `beta` HEAD.
- Preserve the existing `beta` history.
- Make `main` the default branch.
- Keep `beta` as the active integration branch.
- Configure branch protection for both branches.
- Do not rewrite existing Git history.

Feature and fix PRs must explicitly target `beta`. Release and hotfix PRs target `main`.

### General Rules
- Keep feature branches short-lived.
- Use focused commits and pull requests.
- Never force-push protected branches.
- Never merge failing required checks.
- Do not release automatically.
- The maintainer owns final merge and release decisions.

## Note on the review

Before merging, record the review verdict on the pull request, resolve all critical and high-severity findings, pass the relevant local tests and any configured required CI checks, and obtain explicit maintainer approval.

## Before you open a PR

- Run every command under "Tests" in
  [docs/development.md](docs/development.md) from the repository root: the
  git check, the test suite, the validator in text and JSON, and Ruff. Each
  must exit 0. What CI runs is in [docs/ci.md](docs/ci.md).
- Use `py` in place of `python` on Windows if that is how Python is installed.
- Target the branch for your branch type. Feature and fix PRs target `beta`.
  `release/*` and `hotfix/*` PRs target `main`. After a hotfix merges into
  `main`, propagate it to `beta`.
