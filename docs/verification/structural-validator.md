# Structural validator verification

Record for F01.08, the structural validator contract.
Evidence words: Observed means a command was run and its result was seen.
Documented means the repository documentation or code says so, and nothing was
run to show it. Not run means nothing was done.

`<repo>` is the repository path and `$T` is a temporary directory. The contract
and safety sections below are Documented, by inspection of
`scripts/validate_toolkit.py`. What was run is in Evidence.

## The contract

Command: `python scripts/validate_toolkit.py [--root PATH] [--format {text,json}]`.
Without `--root`, the root is the parent of the `scripts` directory. The default
format is text.

- Rule IDs: every finding carries an ID of the form `AAT-STRUCT-NNN`, registered
  in `RULES` and listed in [validator-rules.md](../validator-rules.md). An ID is
  never renumbered or reused, and a retired ID stays reserved. `rule` is a
  required keyword-only argument of `error` and `warn`.
- Severities: `error` and `warning`. Only errors change the exit code. Two rules
  are warnings: `AAT-STRUCT-005` and `AAT-STRUCT-038`.
- Text format: each finding keeps its existing line and ends with the rule ID,
  `ERROR [<source>] <path>: <message> [<rule id>]`. Warnings start with `WARN`
  and are printed before errors. Within a severity the lines are in the order
  the checks reported them. A summary line follows.
- JSON format: one document with the top level keys `schemaVersion` (1), `tool`
  (`validate_toolkit`), `ok`, `fileSet`, `summary` (`errors` and `warnings`
  counts) and `diagnostics`. Each diagnostic has `ruleId`, `severity`, `source`,
  `path` and `message`. Diagnostics are sorted by path, rule ID, severity and
  message. `fileSet` is `git`, `tree`, or `unknown` when building the file set
  raised an unexpected exception, the root could not be opened, or the opened
  root was replaced and the audit stopped with `AAT-STRUCT-004` before the file
  set was enumerated
  (`test_root_replaced_right_after_it_is_opened_is_not_audited`).
- Paths in diagnostics are relative to the root with POSIX separators. The root
  itself is `.`.
- Exit codes: 0 for no errors, 1 for one or more errors, 2 for a usage error. A
  usage error is printed to stderr, also with `--format json`, and no JSON
  document is printed.
- `AAT-STRUCT-001`: `run` calls the file set builder and each top level check
  through one guard. An unexpected `Exception` becomes one error at `.` with the
  check name and the exception class, without a traceback or exception text, and
  the next check runs. If building the file set fails this way, the run stops
  after that error.
- Required-file hints: `AAT-STRUCT-010` says what the missing file must contain.
  Six required files have a specific hint (README.md, LICENSE, the plugin
  manifest, the marketplace, the skill's SKILL.md and the agent file). The
  others get a general hint to restore the file or write it again.
  `AAT-STRUCT-028` gives the same kind of hint for a skill directory without
  SKILL.md.

## Safety properties (Documented)

YAML:

- No yaml module is imported. `parse_simple_yaml` is a hand-written parser for a
  small subset and builds only strings and lists of strings in a dictionary.
- A plain value that starts with `!` (a tag), `&`, `*` or another character in
  the parser's refused set is rejected with `AAT-STRUCT-023`. Inside a quoted
  value, a list item or a block scalar the same text stays a string. In neither
  case is an object constructed.
- A list item, inline or block, that opens with a quote and does not close it
  gives `AAT-STRUCT-021` with the line number, and so does text after the closing
  quote other than a comment or a mapping colon and value. A comma inside a
  quoted item does not split it.
- In an inline list, an item that is a list or mapping with a comma outside
  quotes is not split and gives `AAT-STRUCT-023`. Without such a comma it stays
  text.
- A duplicate key is rejected with `AAT-STRUCT-022`. Parser messages give line
  numbers and fingerprints of unknown keys, never values.

JSON:

- `_load_manifest_json` parses with a hook that rejects a duplicate object key
  at any level (`AAT-STRUCT-051`) and a hook that rejects `NaN` and the
  `Infinity` constants (`AAT-STRUCT-052`). Invalid JSON and a top level value
  that is not an object give `AAT-STRUCT-050`.
- `check_marketplace` also loads `plugin.json` without these hooks, only to
  compare its name. `check_plugin_manifest` reports the defects in that file.

Subprocesses:

- The only program run is git, with a fixed list of arguments and no shell:
  `version` (a probe of the read options), `rev-parse` with
  `--show-toplevel`, `--absolute-git-dir` or `--git-path index`,
  `ls-files -z --stage`, `ls-files -z --others --exclude-standard` and
  `cat-file --batch`. `rev-parse` locates the checkout. `ls-files` lists the
  index and the untracked files, and `cat-file` reads the staged objects.
- The probe, `ls-files` and `cat-file` run with `--no-lazy-fetch` and
  `--no-replace-objects`. `rev-parse` runs without them.
- Object IDs from the index go to `cat-file` on standard input. Text from
  Markdown, YAML and JSON files is never an argument.
- The git executable is resolved once for listing the files and once for reading
  the staged objects, and is refused when it lies in the audited root or is
  directly in the current directory.

Links and the root:

- A run resolves the root once, unless it holds no root descriptor (see below).
  The paths below are judged against that result.
- `_lexical_walk` classifies entries with `is_symlink`,
  `is_dir(follow_symlinks=False)` and a stat that does not follow links, plus a
  junction check in the path-based walk. A link is listed, not descended. An
  entry that is neither a regular file nor a directory is reported and not
  opened.
- Where the platform has descriptor-relative calls, `O_NOFOLLOW` and
  `O_DIRECTORY` (POSIX), `run` opens the resolved root once and holds that
  descriptor. This is the only open by pathname. It refuses a root whose last
  component is a link. The directories above the root are trusted.
- While that descriptor is held, `publishable_files` and `distributable_files`
  do not resolve the root again. The device and inode of the root path, without
  following a link, are compared with the descriptor before each top level check
  and after the last one, and before and after git lists the files or reads the
  staged objects. On a difference the run gives `AAT-STRUCT-004` at `.` and no
  further check runs. Git is still given the root by path, so a root that is
  replaced and put back between two comparisons is not detected. Without a
  descriptor, both functions resolve the root again and nothing is compared.
- `list_directories` and `_lexical_walk` refuse a start path that is absolute or
  holds a `..`, `.` or empty component or a null character. This is on every
  platform and before any access. A start path that goes through a link is not
  listed, also in the path-based walk.
- On such a platform every walk and every listing of the skills directory,
  including those that start below the root, reaches its starting directory
  from the root descriptor, one component at a time with `O_NOFOLLOW`, and each
  directory below it in the same way. A directory replaced by a link after it
  was classified is not listed, whether it is the starting directory, one above
  it or one below it.
- On such a platform `safe_read`, which every file read goes through, opens each
  directory component in the same way and the file with `O_NOFOLLOW` and
  `O_NONBLOCK`. It reads only when the open descriptor is a regular file. A file
  or directory replaced by a link, or a file replaced by a pipe, is not read and
  the open does not wait. A replaced file gives `AAT-STRUCT-003` for a link and
  `AAT-STRUCT-012` for another kind of entry. A directory that was already open
  when it was moved is still the original one, so its content can be read.
- Elsewhere (Windows) there is no descriptor protocol. The walk is by path, and
  a read tests every component for a link or junction, checks the type, opens by
  path and checks the type of the open file. A replacement between a test and
  the following open or listing is not detected.
- On every platform, existence and type tests such as `is_file` and `lstat` are
  still by path, after the link test. A replacement between the two can change
  the answer to such a test, but does not read or list anything. Hard links and
  mounts are not detected.
- A path outside the root, judged as text after `..` is resolved, is refused by
  `safe_read`, `read`, `read_working_copy`, `linked` and `lexical_walk` before
  any metadata or content is accessed. `contains` is the containment test and is
  separate from the link test.
- `linked` compares a path with the recorded links and then tests every
  component between the root and the path for a symbolic link or junction. The
  checks call it before a stat, read or open of a path under the root that did
  not come from the walk (`distributable_files` uses the same component test
  directly). `read` and `read_working_copy` call it again before
  they open a file.
- `check_links` reports every link that the walk or the index shows with
  `AAT-STRUCT-011`. In tree mode this includes a link that only the first walk,
  the one that lists the files, met. It is not followed later in the run.
  `check_distributable` reports in the same way a link that `check_links` did
  not report and that its own walk meets, that its listing of the skills
  directory meets directly in it, such as a skill directory replaced by a link,
  or that its direct tests of the template, the skills directory and the agents
  directory find. A link is reported once.
- A `.git` entry that is a link is refused before git is run.
- These checks cover the validator's own file access. Git is a separate program
  and can read its own configuration, and the repository of a linked work tree,
  outside the root.

Path escapes:

- Markdown: an absolute target gives `AAT-STRUCT-014`. A relative target is
  normalised as text and gives `AAT-STRUCT-013` when it leaves the root, before
  any existence check. A target in the repository but outside its skill
  directory gives `AAT-STRUCT-082`.
- Manifest: a path that does not start with `./` or holds a null character gives
  `AAT-STRUCT-064`. A `..` segment, or a normalised path that leaves the root,
  gives `AAT-STRUCT-015`. A path through a link gives `AAT-STRUCT-016`. The
  target is not tested for existence in any of these cases.
- Marketplace: the plugin entry `source` has the same refusals, and any string
  other than `./` also gives `AAT-STRUCT-060`. A value that is not a string gives
  `AAT-STRUCT-064` only.

## Acceptance criteria

Test names are in `scripts/test_validate_toolkit.py`. Observed here means the
targeted run on Python 3.13 during development (see Evidence). It does not mean
the full suite.

| AC | Criterion | Tests | Evidence |
|---|---|---|---|
| AC01 | Valid structure returns success | ContractCase: `test_contract_valid_fixture`. FixtureCase: `test_unmodified_copy_passes`, `test_cli_exit_codes` | Observed for the new test. The existing tests belong to the full suite, not recorded here |
| AC02 | Invalid structure returns a non-zero exit status | ContractCase: every test except `test_contract_valid_fixture` checks exit 1 on a broken fixture. LinkAndRootCase: `test_inaccessible_root_is_a_usage_error` (exit 2). FixtureCase: `test_cli_exit_codes` | Observed for the new tests. The existing test belongs to the full suite, not recorded here |
| AC03 | Diagnostics identify the file and rule | ContractCase: the tests that use `assert_finding` check rule ID, path and severity. LinkAndRootCase: `test_rule_is_required_and_keyword_only`. RuleRegistryCase: `test_rule_registry_call_sites_pass_a_registered_literal`, `test_rule_registry_ids_are_all_used`, `test_rule_registry_ids_are_unique_and_well_formed`, `test_rule_registry_matches_the_documentation` | Observed |
| AC04 | Machine-readable output | ContractCase: `test_contract_json_output`, `test_contract_deterministic_ordering` | Observed |
| AC05 | Missing files produce actionable errors | ContractCase: `test_contract_missing_manifest`, `test_contract_missing_skill_md`. LinkAndRootCase: `test_required_file_that_is_a_link_is_missing`. FixtureCase: `test_missing_agent_file`, `test_missing_boundaries_doc`, `test_missing_skill_reference` | Observed for the new tests. The existing tests belong to the full suite, not recorded here |
| AC06 | Malformed YAML does not crash or execute objects | ContractCase: `test_contract_malformed_yaml`. InternalErrorCase: `test_internal_error_in_one_check_is_contained`, `test_internal_error_in_every_check_is_contained`. FixtureCase: `test_unsupported_yaml_is_tagged_toolkit_not_claude` | Observed for the new tests. The existing test belongs to the full suite, not recorded here |
| AC07 | Files outside the workspace are not traversed | ContractCase: `test_contract_traversal_attempt`, `test_contract_symlink_escape`. LinkAndRootCase: `test_required_file_that_is_a_link_is_missing`, `test_marketplace_source_manifest_that_is_a_link_is_missing`, `test_link_in_an_unlistable_directory_is_not_followed`, `test_read_refuses_a_link`, `test_lexical_walk_never_stats_a_link_target`. InternalErrorCase: `test_internal_error_in_check_links_still_follows_no_link`, `test_allowlist_path_outside_the_root_is_not_printed`. BoundaryCase: `test_external_file_symlink_rejected_and_not_read`, `test_directory_symlink_rejected_and_not_descended`, `test_linked_git_entry_is_rejected_without_running_git` | Observed for the new tests. The existing tests belong to the full suite, not recorded here. The tests cover the validator's own access in the traversal and link cases they inject. Git still receives the root by path and can observe a linked work tree. A root that is replaced and put back between two identity comparisons is not detected. Without a descriptor, the path-based mode does not compare identity. See Links and the root above |
| AC08 | Existing behaviour is preserved where useful | The existing cases: FixtureCase, BoundaryCase, PluginManifestCase, MarketplaceCase, PackageAuditCase, PluginStructureCase, PluginBoundaryCase. Intended differences are listed below | Full suite not recorded here |

## Required tests

| Required test | ContractCase test |
|---|---|
| Valid fixture | `test_contract_valid_fixture` |
| Missing manifest | `test_contract_missing_manifest` |
| Malformed manifest | `test_contract_malformed_manifest` |
| Missing SKILL.md | `test_contract_missing_skill_md` |
| Missing required metadata | `test_contract_missing_required_metadata` |
| Malformed YAML | `test_contract_malformed_yaml` |
| Duplicate component identifiers | `test_contract_duplicate_component_ids` |
| Broken internal reference | `test_contract_broken_internal_reference` |
| Traversal attempt | `test_contract_traversal_attempt` |
| Symlink escape | `test_contract_symlink_escape` |
| Deterministic ordering | `test_contract_deterministic_ordering` |
| JSON output validation | `test_contract_json_output` |

## Behaviour changed on purpose

The resulting behaviour was confirmed by inspection of the code (Documented).
The runs listed under Evidence were made during development, and later commits
changed some of the behaviour listed here.

Diagnostic improvements:

- The messages for a missing required file and a missing SKILL.md are longer,
  because they now say what to create.
- A finding whose path is outside the root prints `.` as its path. This is about
  finding paths. The usage error for a root that is not a directory still prints
  the root as given.
- Text output escapes characters that stdout cannot encode, such as those in an
  undecodable file name, and control characters and line breaks in the path and
  message. JSON output and `validate_diagnostics()` share one function that
  doubles literal backslashes, replaces lone surrogates with literal escapes and
  then sorts, as described in [validator-rules.md](../validator-rules.md). Text
  output does not double backslashes.
- When a skills directory is a link or cannot be listed, or `check_skills`
  crashes, the skill inventory is unknown and missing preloaded skills are not
  reported. An unlistable directory gives `AAT-STRUCT-004`.
- When `check_secrets` crashes, unused allowlist entries are not reported. That
  would depend on a result that does not exist, and the crash itself is an error
  (`AAT-STRUCT-001`).
- The walk skips an entry that is gone when its metadata is read. It is not
  reported as an irregular entry.
- A Markdown link whose target lies below a regular file is broken
  (`AAT-STRUCT-080`). `AAT-STRUCT-081` is for a target whose existence cannot be
  determined, for example for lack of permission.

Syntax:

- A comment after a quoted list item, or after an inline list, is ignored.
- A list item that opens with a quote and does not close it, or has other text
  after the closing quote, is malformed (`AAT-STRUCT-021`). A comma inside a
  quoted item does not split it.
- In an inline list, a nested list or mapping with several entries is
  unsupported (`AAT-STRUCT-023`). It was split at its commas before.
- The validator docstring lists the supported YAML subset.

Hardening:

- A required file that is a link, or lies beneath one, also gives the
  missing-file error (`AAT-STRUCT-010`). A marketplace source whose
  `plugin.json` is a link gives the error that the source does not contain it
  (`AAT-STRUCT-083`). Neither follows the link.
- The walk cannot see a link inside a directory that cannot be listed, so such a
  link gets only the directory's `AAT-STRUCT-004` error. A link that the index
  records is still reported, and so is a required path that goes through a link.
- Reads, walks and listings are anchored at the root descriptor, and a path
  outside the root is refused before any access, as described under Links and
  the root.
- A publishable working copy that is refused as a link or an irregular entry,
  and that `check_links` did not report, gives an error (`AAT-STRUCT-003` or
  `AAT-STRUCT-012`), so a late swap cannot leave it unscanned without a finding.
- A non-UTF-8 copy leaves the secret scan of its file incomplete. The file still
  gives only the warning `AAT-STRUCT-005`. An unused allowlist entry for a file
  that was not fully scanned, for this or another reason, is the error
  `AAT-STRUCT-006`, so the exit code is 1. It is not reported as stale
  (`AAT-STRUCT-099`), because that is not known.

Approved compatibility changes:

- A root whose inspection raises an access error is a usage error (exit 2). The
  message names only the exception class. The tests simulate the exception.
- `validate()` and `validate_diagnostics()` can raise `RootError`, because the
  `Validator` constructor raises it when the root cannot be resolved.
- With descriptor support, a root that cannot be opened when the checks start
  gives one `AAT-STRUCT-004` error with the file set `unknown`, and nothing else
  is checked. This replaces the separate findings for such a root when
  `validate()` or `validate_diagnostics()` is called directly on a missing
  directory.

## Evidence (Observed)

- The first 31 new tests (12 in ContractCase, 8 in LinkAndRootCase, 4 in
  RuleRegistryCase, 7 in InternalErrorCase), as first committed in `b5ccd79`,
  were run on Python 3.13 with the new test file against the validator at the
  base revision `c93d50f`. All 31 failed
  or errored: 119 failures and 36 errors counting subtests, exit 1.
- That result shows that the new tests do not pass on the old validator. It does
  not show that each tested behaviour was wrong there: a test also fails when
  the interface it calls does not exist.
- Targeted runs of the new and related tests passed on Python 3.13 during
  development.
- The full suite on Python 3.13 and 3.11, the validator in both formats,
  `claude plugin validate --strict` and the automated code review are run at the
  final revision and reported with the pull request. They are not recorded in
  this file.

## Known limits (Not run or not covered)

- The Markdown link pattern can be slow (roughly quadratic) on a very long line
  of `[` characters. It was left unchanged to keep link behaviour identical.
- Junction handling was tested only with simulated junctions. Not run on
  Windows.
- The rule catalogue has 78 IDs, and some IDs group closely related conditions.
  IDs are permanent from this release.
