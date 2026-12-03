# JSON output schemas

The toolkit prints two JSON documents. Each has a versioned schema in JSON
Schema Draft 2020-12, so a CI job or another consumer can rely on its shape.
No command loads the schemas: they describe the output, and
`scripts/test_schemas.py` checks that the real output conforms. Exit codes,
text output and stderr have no schema; see [cli.md](cli.md).

Example documents are in `schemas/examples/valid/` and
`schemas/examples/invalid/`. They are data about version 1, not golden output.
References in a schema are local, and no schema is fetched from a network.

## Validation report

Schema: `schemas/validation-report.v1.schema.json`. Produced, with the same
bytes, by `python scripts/validate_toolkit.py --root PATH --format json` and
`python scripts/aat.py validate --root PATH --format json`. `tool` is the same
for both commands.

| Field | Type | Value |
|---|---|---|
| `schemaVersion` | integer | `1` |
| `tool` | string | `validate_toolkit` |
| `ok` | boolean | true exactly when `errors` is 0 |
| `fileSet` | string | `git` (a checkout), `tree` (a plain directory) or `unknown` (the file set could not be determined; `ok` is then false) |
| `summary` | object | `errors` and `warnings`, each an integer of 0 or more, equal to the number of diagnostics with that severity |
| `diagnostics` | array | The findings, sorted by `path`, `ruleId`, `severity` and `message` |

Each diagnostic has:

| Field | Type | Value |
|---|---|---|
| `ruleId` | string | `AAT-STRUCT-` and three digits; see [validator-rules.md](validator-rules.md) |
| `severity` | string | `error` or `warning` |
| `source` | string | `claude` (a documented Claude Code requirement or behaviour) or `toolkit` (a convention of this repository) |
| `path` | string | Relative to the root, never with a leading slash; `.` is the root or a path outside it |
| `message` | string | Not empty; the wording is not part of the contract |

## Doctor report

Schema: `schemas/doctor-report.v1.schema.json`. Produced by
`python scripts/aat.py doctor --root PATH --format json`.

| Field | Type | Value |
|---|---|---|
| `schemaVersion` | integer | `1` |
| `tool` | string | `aat doctor` |
| `ok` | boolean | false exactly when a required check is MISSING, UNSUPPORTED or UNKNOWN |
| `checks` | array | At least one check, in the order listed in [cli.md](cli.md) |

Each check has:

| Field | Type | Value |
|---|---|---|
| `id` | string | Lowercase letters, digits and hyphens, starting with a letter; unique in the document |
| `required` | boolean | Whether a failing status makes `ok` false |
| `status` | string | `OK`, `MISSING`, `UNSUPPORTED`, `UNVERIFIED` or `UNKNOWN` |
| `detail` | string | Not empty; the wording is not part of the contract |

## Versioning

`schemaVersion` is one integer for each document type. It is independent of
the product version, and the two documents version separately. The version is
also in the schema file name, so a new version adds a file and leaves the old
one unchanged.

Read `tool` and `schemaVersion` first. If the pair is not one you know, stop:
the document is unsupported.

## Required fields

Every field listed above is required at its level, and none may be null. A
run that produces no document (a usage error, a bad root or an internal error,
exit 2 or 3 with empty stdout) has nothing to validate. Check the exit code
before parsing: exit 1 from `validate` and exit 3 from `doctor` can come with
a document. Do not treat a missing document as a pass.

A schema cannot express the relations between fields described above, such as
`ok` and the counts. The contract tests check them separately.

## Unknown fields

The schemas are closed at every level: a field that the schema does not name
fails validation. This keeps accidental data, such as an absolute path or a
host name, out of output that may be pasted into an issue.

## Compatibility policy

| Change | Action |
|---|---|
| Add, remove or rename a field, change a type or meaning, change an enum | New `schemaVersion` and a new schema file |
| New rule ID that matches the pattern, new doctor check ID, message or detail wording | No version change |
| Make a released version accept a different set of documents | Not allowed, except to correct a schema that rejects real output of that version; recorded on this page |
| `title`, formatting | No version change |

Because the schemas are closed, even a new optional field needs a new version.
The schema of a version stays in the repository while a supported release
emits it. There is no migration tool: run the command again.

No corrections have been made to version 1.
