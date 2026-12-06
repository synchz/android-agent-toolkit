---
name: android-inspect-project
description: Inspect an existing Android project statically and report its build layout, versions, modules, languages, UI toolkit, indicators and test source sets, each with the file and line it came from. Use when you need to know how an Android app repository is structured before changing it, or when asked what Gradle setup, modules or libraries a project uses. It reads files only and never runs Gradle, the wrapper or any project script.
argument-hint: "[project-path]"
allowed-tools: Read Glob Grep
---

# Inspect an Android project

Arguments supplied with this invocation: `$ARGUMENTS`

Produce a factual report of an Android project's structure, based on a
ProjectProfile: the static, read-only description that `aat inspect` prints.
Every fact in the report cites the file and line it came from. Facts that
cannot be established statically are reported as unknown, never guessed.

The fields, statuses, reason codes and finding codes you report are listed in
[references/profile-fields.md](references/profile-fields.md). Read that file
before step 3 and before writing the report.

This skill inspects and reports only. It does not change files, recommend an
architecture, fix the build or check that the project builds.

## Inputs

| Input | How to resolve it |
|---|---|
| Target project path | Argument, else the current working directory. |
| Toolkit path | The directory that holds this toolkit's `scripts/aat.py`: the toolkit checkout, or the plugin root when the toolkit is installed as a plugin. If you cannot tell where it is, ask the user once. If there is none, use step 3. |

## Rules

- Never run `./gradlew`, `gradlew.bat`, `gradle`, any build, sync or test task,
  a JVM, or any script that belongs to the project. Static inspection reads
  files; it never executes them.
- Never open `local.properties`, `gradle.properties`, `keystore.properties`,
  `google-services.json`, `.env` files, key stores (`*.jks`, `*.keystore`),
  keys or any other credential file, and never copy their contents into the
  report.
- Never fill in a value that was not read from a file. An absent or
  unreadable fact is reported with its status and reason.
- Every reported fact names its evidence: a path relative to the project root
  and a line number (line 0 means the existence of the file or directory).
- Report unsupported structures and the support status as found; do not
  explain them away or work around them.
- Do not write any file. The report goes in the conversation.

## Procedure

### 1. Confirm the target

Check that the target is an Android app repository and not this toolkit's
own repository. The toolkit holds `.claude-plugin/plugin.json` and
`scripts/aat.py` and no Gradle project. If the target is the toolkit, stop
and ask for the app's path.

### 2. Run the static discovery command

When the toolkit's `scripts/aat.py` is available, run exactly:

```
python <toolkit>/scripts/aat.py inspect --root <project> --format json
```

Use `py` in place of `python` on Windows if that is how Python is installed.
The command is a Python script that reads files under `<project>`. It never
runs the project's Gradle build, starts no process and writes no file. It
prints one ProjectProfile as JSON on standard output.

Exit codes:

| Code | Meaning | What to do |
|---|---|---|
| 0 | A profile was printed, whatever its support status | Go to step 4. |
| 2 | Usage error, or the root is missing, not a directory or unreadable | Report the message, check the path, and do not retry with guessed paths. |
| 3 | Internal error | Report it as a toolkit error and fall back to step 3. |

If Python 3.11 or newer is not available, or the command is not found, say so
and use step 3.

### 3. Manual inspection fallback

Only when step 2 cannot run. Inspect with Read, Glob and Grep only, following
the same rules and the field list in
[references/profile-fields.md](references/profile-fields.md). Look at the
settings file, the root and module build scripts, `gradle/libs.versions.toml`,
`gradle/wrapper/gradle-wrapper.properties`, and each module's `src` tree.
Skip `build` directories and names that start with `.`, and do not follow
symbolic links.

State at the top of the report that it is a manual inspection, not produced
by `aat inspect`, and not validated against the ProjectProfile schema.

### 4. Report

Summarise the profile in this order. Cite evidence as `path:line` for every
detected value. For every value whose status is `not-detected` or `unknown`,
give the status and the reason code instead of a value.

1. **Support**: `support.status` (`supported`, `partial` or `unsupported`)
   and every reason code. Say that support describes how much of the project
   the static rules cover, not whether the project builds.
2. **Discovery**: mode static, build scripts executed false, files read, and
   whether a limit was reached.
3. **Workspace**: Gradle root, settings file, root build file, DSL, wrapper
   and `buildSrc`; the project name and whether the module inventory is
   complete.
4. **Versions**: Gradle, Android Gradle Plugin and Kotlin, each with its
   support level (`supported`, `unsupported`, `unverified` or `unknown`).
5. **Modules**: for each module, its Gradle path and directory, then the
   type, applied plugins, namespace and SDK levels, languages (Kotlin and Java
   file counts), UI toolkit (Compose and XML layouts), dependency injection,
   persistence and networking indicators, and test source sets with their
   kind.
6. **Unknowns**: a list of every field with status `unknown`, its path in the
   profile and its reason. Write "none" when there are none.
7. **Findings**: every finding with severity, code, `path:line` and message.
   List the `unsupported` findings first.

Keep to what the profile says. Do not add versions, libraries or modules from
memory, and do not infer a module type, language or library that the profile
does not report.
