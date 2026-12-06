# ProjectProfile fields

The fields, statuses and codes of a ProjectProfile (`schemaVersion` 1), as
printed by `aat inspect`. Use this file to read a profile, and as the rule set
for a manual inspection when the command cannot run.

## Observation statuses

Every observed value carries a status. A value is never omitted and never
null.

| Status | Means | Value | Reason | Evidence |
|---|---|---|---|---|
| `detected` | A rule matched in a file that was read | The value; may be empty when the fact is a presence | Empty | At least one entry |
| `not-detected` | Every place the rule looks was read and holds nothing | Empty | What was absent | May be empty |
| `unknown` | The fact cannot be established statically, or a needed file is missing or unreadable | Empty | Why | May point at the construct that prevented it |

Evidence is a path relative to the project root, a 1-based line (0 when the
evidence is the existence of the file or directory) and the id of the rule
that matched. Evidence lists hold at most 5 entries.

Count observations (`kotlin`, `java`, `xmlLayouts`) carry `fileCount`, which is
greater than 0 exactly when the status is `detected`. Indicator sets and test
source sets carry `items`, which is not empty exactly when `detected`.

## Top-level fields

| Field | Contents |
|---|---|
| `discovery` | `mode` (always `static`), `buildScriptsExecuted` (always `false`), `filesRead`, `limitReached` |
| `support` | `status` (`supported`, `partial`, `unsupported`) and sorted `reasons` |
| `workspace` | `gradleRoot`, `settingsFile`, `rootBuildFile`, `dsl`, `wrapper`, `buildSrc` |
| `settings` | `projectName`, `moduleInventory` |
| `versionCatalog` | `file`, `libraries` (alias, `group:name`, version), `plugins` (alias, id, version) |
| `environment` | `gradle`, `androidGradlePlugin`, `kotlin`, each with a `support` of `supported`, `unsupported`, `unverified` or `unknown` (`unknown` unless detected) |
| `modules` | One entry per module, sorted by Gradle path |
| `findings` | Sorted by path, line, code and message |

Per module: `path` (`:` for the root project), `directory` (`.` for the root,
empty when unknown), `declaredIn`, `buildFile`, `buildScript` (`dsl`, `type`,
`plugins`, `namespace`, `compileSdk`, `minSdk`, `targetSdk`), `sources`
(`kotlin`, `java`, `compose`, `xmlLayouts`), `indicators`
(`dependencyInjection`, `persistence`, `networking`) and `testSourceSets`
(items with `name`, `kind` of `unit`, `instrumented` or `fixtures`,
`directory`, Kotlin and Java file counts).

## Support status

1. `unsupported` when a finding is `no-gradle-project`,
   `unsupported-build-system`, `multiple-gradle-roots` or
   `conflicting-settings-files`.
2. Otherwise `partial` when another finding has severity `unsupported`, the
   module inventory is `unknown` (`module-inventory-unknown`), or a version
   has support `unsupported`, `unverified` or `unknown`
   (`environment-unsupported`, `environment-unverified`,
   `environment-unknown`).
3. Otherwise `supported`, with no reasons.

Support describes how much of the project the static rules cover. It says
nothing about whether the project builds.

## Reason codes

| Code | Status | Meaning |
|---|---|---|
| `file-missing` | unknown | The file that would hold the fact does not exist |
| `no-gradle-root` | unknown | No Gradle root was found; nothing below it was inspected |
| `ambiguous` | unknown | Several candidates and no static rule to choose, for example both `build.gradle` and `build.gradle.kts` |
| `not-literal` | unknown | The value is computed, not a literal |
| `dynamic-include` | unknown | A settings `include` argument is not a string literal; the module list may be incomplete |
| `file-too-large`, `not-utf8`, `unreadable`, `symbolic-link`, `not-regular-file` | unknown | The file could not be read under the reading rules |
| `parse-error` | unknown | The version catalog is not valid TOML |
| `limit-reached` | unknown | A walk or list limit stopped the search |
| `convention-plugin` | unknown | The module applies plugins that are not recognised, so build logic lives elsewhere and an absence cannot be claimed |
| `unresolved-alias` | unknown | A `libs.` reference has no entry in the catalog |
| `module-directory-missing` | unknown | The module is included but its directory does not exist |
| `no-declaration-found` | unknown | No declaration of the plugin or version was found in any file read |
| `custom-source-sets` | unknown | A `sourceSets` block exists and no standard test source set directory was found |
| `not-present` | not-detected | The optional file or directory does not exist |
| `no-android-block` | not-detected | The build script has no `android` block |
| `not-declared` | not-detected | The file or block was read and does not declare the value |
| `no-type-plugin` | not-detected | No plugin that sets a module type is applied |
| `no-source-directory` | not-detected | The module has no `src` directory |
| `no-kotlin-source`, `no-java-source`, `no-layout-resource` | not-detected | The source tree holds no such file |
| `no-compose-indicator` | not-detected | No Compose rule matched |
| `no-known-indicator` | not-detected | No indicator rule of that category matched |
| `no-test-source-set` | not-detected | `src` exists and holds no test source set directory |

## Finding codes

| Code | Severity | When |
|---|---|---|
| `no-gradle-project` | unsupported | No settings or build file at the root or up to two levels below it |
| `unsupported-build-system` | unsupported | No Gradle root, and a Maven, Bazel or Buck file at the root |
| `multiple-gradle-roots` | unsupported | No settings file at the root and several below it at the same depth |
| `conflicting-settings-files` | unsupported | `settings.gradle` and `settings.gradle.kts` in the same Gradle root |
| `dynamic-module-inclusion` | unsupported | An `include` argument is not a string literal |
| `composite-build` | unsupported | `includeBuild` outside `pluginManagement`, or `includeFlat`; included builds are not inspected |
| `custom-project-directory` | unsupported | A `projectDir` assignment that is not `file("<literal>")` |
| `kotlin-multiplatform` | unsupported | A Kotlin Multiplatform plugin is applied |
| `settings-file-missing` | warning | The Gradle root was found through a build file only |
| `file-too-large`, `not-utf8`, `unreadable-file` | warning | A file needed for an observation could not be read |
| `limit-reached` | warning | A walk or list limit was reached |
| `module-directory-missing` | warning | An included module has no directory |
| `build-file-missing` | warning | A module directory has no build file |
| `conflicting-build-files` | warning | `build.gradle` and `build.gradle.kts` in one directory |
| `custom-version-catalog` | warning | A catalog other than the default one is configured; only the default is read |
| `version-catalog-parse-error` | warning | The default catalog is not valid TOML |
| `unresolved-catalog-alias` | warning | A `libs.` reference has no catalog entry |
| `custom-source-sets` | warning | A `sourceSets` block in a module build script |
| `nested-gradle-root` | info | The Gradle root is a subdirectory of the inspected root |
| `symbolic-link-skipped` | info | A link was found and not followed |
| `unusual-file-name` | info | A file name is not valid UTF-8 or holds a control character or backslash, and was skipped |
| `included-plugin-build` | info | `includeBuild` inside `pluginManagement`; not inspected |
| `convention-plugin` | info | A module applies only plugins that are not recognised |

## Reading rules for a manual inspection

- Read files only. Never run Gradle, the wrapper, a JVM or a project script.
- Never open `local.properties`, `gradle.properties`, `keystore.properties`,
  `google-services.json`, `.env` files, key stores or keys.
- Do not follow symbolic links. Skip names that start with `.`, and `build`
  and `node_modules` directories.
- Copy into the report only `rootProject.name`, module paths, literal project
  directories, plugin ids and versions, catalog aliases, coordinates and
  versions, `namespace`, SDK levels, and the Gradle version in the wrapper
  distribution URL. A computed value is `unknown` with reason `not-literal`.
