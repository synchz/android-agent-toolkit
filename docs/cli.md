# Command line

`scripts/aat.py` runs the toolkit's basic checks from a terminal, without a
Claude Code session. It needs Python 3.11 or newer and only the standard
library. There is nothing to install. In this page `aat` means
`python scripts/aat.py`.

| Command | Result |
|---|---|
| `aat --version` | Prints `aat <version>`, read from the plugin manifest next to the script (never from `--root`). `aat unknown` if it has no usable version |
| `aat --help`, `aat validate --help`, `aat doctor --help` | Lists the options |
| `aat validate --root PATH [--format text\|json]` | Runs the structural validator on `PATH` |
| `aat doctor --root PATH [--format text\|json]` | Reports prerequisites |

| Option | Meaning |
|---|---|
| `--root PATH` | Required by both commands; there is no default. A link to a readable directory is resolved. A path that starts with a dash is written `--root=PATH` |
| `--format` | `text` (default) or `json`. JSON is one document on stdout, with no other output there |
| `--version` | Print the version and exit |
| `--help`, `-h` | Print help and exit |

Results go to stdout. Usage and internal errors are one line on stderr and do
not repeat the arguments. Output has no colour. No file is written and no
network connection is opened by the CLI itself.

## validate

Output and exit code are those of `scripts/validate_toolkit.py` on the same
root, unchanged. The rules and the JSON document are described in
[validator-rules.md](validator-rules.md); the schemas of both JSON documents are
in [schemas.md](schemas.md). Claude Code is not needed. In a git
checkout, the validator runs fixed, read-only git commands.

## doctor

Text output is one line per check, `<id> <STATUS> <detail>`, then a summary.
JSON output has `schemaVersion`, `tool`, `ok` and `checks`; each check has
`id`, `required`, `status` and `detail`. `ok` is true exactly when the exit
code is 0. The checks, in order:

| Check | Required | Statuses |
|---|---|---|
| `python` | Yes | OK at 3.11 or newer, otherwise UNSUPPORTED |
| `platform` | No | OK on Linux and macOS, otherwise UNVERIFIED |
| `root` | Yes | OK. A bad root exits 2 before any check |
| `git` | No | OK or MISSING. Needed to validate a git checkout |
| `claude` | Yes, for plugin use | See below |

`doctor` looks for `claude` on PATH. If it is found, doctor **runs it once**,
as `claude --version`, with no shell, no input and a time limit. Whatever
executable is first on PATH is the one that runs. `validate` never runs it.

| Status | Meaning for `claude` |
|---|---|
| OK | The version is one this toolkit was tested with |
| UNVERIFIED | Another version. [compatibility.md](compatibility.md) calls these untested, not known to fail |
| UNKNOWN | Found, but the probe failed or gave no readable version |
| MISSING | Not found on PATH |

UNSUPPORTED is not used for `claude`. A required check that is MISSING,
UNSUPPORTED or UNKNOWN gives exit 3. UNVERIFIED does not change the exit code.

## Exit codes

| Code | Meaning | Produced by |
|---|---|---|
| 0 | Success | `--version`, `--help`, `validate`, `doctor` |
| 1 | Validation findings indicate failure | `validate` |
| 2 | Invalid usage or configuration, including a bad root | Every command |
| 3 | Missing prerequisite, or an execution or environment error | `doctor`; any command after an unexpected error, as `aat: internal error (<class>)` |

Deviation: some validator findings describe an execution or environment
problem, which the table above would place under 3. Examples are
AAT-STRUCT-001 (a check failed internally), AAT-STRUCT-002 (git cannot audit
the checkout) and AAT-STRUCT-004 (a directory cannot be opened, or the root
was replaced). The validator reports these as errors and exits 1, and
`aat validate` keeps that code so the two never disagree. Read `ruleId` in the
JSON output to tell them apart.

## Examples

```
python scripts/aat.py --version
python scripts/aat.py validate --root .
python scripts/aat.py validate --root . --format json
python scripts/aat.py doctor --root .
```
