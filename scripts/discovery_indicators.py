"""Dependency injection, persistence and networking indicators.

discover_indicators(ctx, module, other_dirs, catalog, build_script) returns the
`indicators` part of one module: which known libraries of the three
categories its build script declares and its sources import, each with
evidence.

The build script is read with comments blanked. A string literal of the form
`group:name` or `group:name:version` is a dependency coordinate. A `libs.`
accessor chain is resolved through the catalog index of
discovery_build.discover_version_catalog by the longest prefix that names a
library; `libs.plugins.`, `libs.versions.` and `libs.bundles.` are not
dependencies, and a chain without a library gives an unresolved-catalog-alias
finding. Applied plugins are taken from the module's `buildScript.plugins`.
Kotlin and Java files below `<module directory>/src`, other module
directories excluded and at most the source size limit each, are scanned
for import lines and annotation lines, comments and strings blanked.

An indicator says that a library is declared or imported, never that it is
used at run time. A category without a match is not-detected only when the
build script was read and the module type is known; otherwise it is unknown
with the reason.

Static only: this module starts no process, evaluates no text, reads no
environment variable and opens no network connection. Standard library only.
"""

import re

import discovery_core as core

CATEGORIES = ("dependencyInjection", "persistence", "networking")

# (category, id, plugin ids, coordinates, import prefixes, annotations).
# A coordinate name ending in "*" matches every name with that prefix. The
# order matters: the first indicator that matches a coordinate or an import
# takes it, so hilt comes before dagger.
INDICATORS = (
    ("dependencyInjection", "hilt", ("com.google.dagger.hilt.android",),
     ("com.google.dagger:hilt-*", "androidx.hilt:*"), ("dagger.hilt.",),
     ("HiltAndroidApp", "AndroidEntryPoint", "HiltViewModel")),
    ("dependencyInjection", "dagger", (),
     ("com.google.dagger:dagger", "com.google.dagger:dagger-*"), ("dagger.",), ()),
    ("dependencyInjection", "koin", (), ("io.insert-koin:*",), ("org.koin.",), ()),
    ("dependencyInjection", "kodein", (), ("org.kodein.di:*",), ("org.kodein.di",), ()),
    ("dependencyInjection", "kotlin-inject", (), ("me.tatarka.inject:*",),
     ("me.tatarka.inject",), ()),
    ("persistence", "room", ("androidx.room",), ("androidx.room:*",), ("androidx.room.",), ()),
    ("persistence", "sqldelight", ("app.cash.sqldelight",), ("app.cash.sqldelight:*",),
     ("app.cash.sqldelight",), ()),
    ("persistence", "datastore", (), ("androidx.datastore:*",), ("androidx.datastore.",), ()),
    ("persistence", "realm", ("io.realm.kotlin",), ("io.realm.kotlin:*",),
     ("io.realm.kotlin",), ()),
    ("persistence", "objectbox", ("io.objectbox",), ("io.objectbox:*",), ("io.objectbox",), ()),
    ("networking", "retrofit", (), ("com.squareup.retrofit2:*",), ("retrofit2.",), ()),
    ("networking", "okhttp", (), ("com.squareup.okhttp3:*",), ("okhttp3.",), ()),
    ("networking", "ktor-client", (), ("io.ktor:ktor-client-*",), ("io.ktor.client",), ()),
    ("networking", "apollo", ("com.apollographql.apollo", "com.apollographql.apollo3"),
     ("com.apollographql.apollo:*", "com.apollographql.apollo3:*"),
     ("com.apollographql.apollo",), ()),
    ("networking", "volley", (), ("com.android.volley:volley",), ("com.android.volley",), ()),
    ("networking", "grpc", (), ("io.grpc:*",), ("io.grpc.",), ()),
)
CATEGORY_OF = {entry[1]: entry[0] for entry in INDICATORS}

COORDINATE_PART = re.compile(r"^[A-Za-z0-9_.-]+$")
ACCESSOR = re.compile(r"(?<![\w$.])libs\s*\.\s*([A-Za-z0-9_]+(?:\s*\.\s*[A-Za-z0-9_]+)*)")
NOT_LIBRARIES = ("plugins", "versions", "bundles")
IMPORT = re.compile(r"^[ \t]*import[ \t]+(?:static[ \t]+)?([A-Za-z_][\w.]*)", re.M)
ANNOTATION = re.compile(r"^[ \t]*@([A-Za-z_]\w*)\b", re.M)
SOURCE_SUFFIXES = (".kt", ".java")


def _coordinate_matches(pattern, coordinate):
    group, name = pattern.split(":")
    found_group, found_name = coordinate.split(":")
    if group != found_group:
        return False
    if name.endswith("*"):
        return found_name.startswith(name[:-1])
    return found_name == name


def indicator_for_coordinate(coordinate):
    """The indicator id of a `group:name` coordinate, or None."""
    for _, indicator, _, coordinates, _, _ in INDICATORS:
        if any(_coordinate_matches(p, coordinate) for p in coordinates):
            return indicator
    return None


def indicator_for_import(name):
    """The indicator id of an imported name, or None."""
    for _, indicator, _, _, prefixes, _ in INDICATORS:
        if name.startswith(prefixes):
            return indicator
    return None


def _indicator_for_annotation(name):
    for _, indicator, _, _, _, annotations in INDICATORS:
        if name in annotations:
            return indicator
    return None


def _indicator_for_plugin(plugin_id):
    for _, indicator, plugin_ids, _, _, _ in INDICATORS:
        if plugin_id in plugin_ids:
            return indicator
    return None


def _coordinate(literal):
    """`group:name` of a literal `group:name` or `group:name:version`, or None."""
    if literal is None:
        return None
    parts = literal.split(":")
    if len(parts) not in (2, 3) or not all(COORDINATE_PART.match(p) for p in parts[:2]):
        return None
    if len(parts) == 3 and not parts[2]:
        return None
    return "%s:%s" % (parts[0], parts[1])


def _build_script_matches(ctx, path, catalog):
    """(indicator id, evidence) pairs of one readable build script."""
    text, _ = ctx.read_text(path, core.MAX_SCRIPT_BYTES)
    if text is None:
        return []
    stripped = core.strip_comments(text)
    found = []
    for start, end in core.string_spans(stripped):
        coordinate = _coordinate(core.string_literal(stripped[start:end]))
        indicator = coordinate and indicator_for_coordinate(coordinate)
        if indicator:
            found.append((indicator, core.evidence(path, core.line_of(stripped, start),
                                                   "dependency-coordinate")))
    libraries = catalog.get("libraries", {}) if isinstance(catalog, dict) else {}
    for match in ACCESSOR.finditer(core.mask_strings(stripped)):
        segments = re.sub(r"\s+", "", match.group(1)).split(".")
        if segments[0] in NOT_LIBRARIES:
            continue
        line = core.line_of(stripped, match.start())
        entry = None
        for size in range(len(segments), 0, -1):
            entry = libraries.get(".".join(segments[:size]))
            if entry is not None:
                break
        if entry is None:
            ctx.add_finding("unresolved-catalog-alias", "warning", path, line,
                            "The library alias libs.%s has no entry in the version catalog."
                            % ".".join(segments))
            continue
        indicator = indicator_for_coordinate(entry["module"])
        if indicator:
            found.append((indicator, core.evidence(path, line, "dependency-catalog-alias")))
    return found


def _plugin_matches(plugins):
    found = []
    for plugin in plugins:
        indicator = _indicator_for_plugin(plugin["id"])
        if indicator and plugin["applied"] and plugin["evidence"]:
            first = plugin["evidence"][0]
            found.append((indicator, core.evidence(first["path"], first["line"],
                                                   "plugin-indicator")))
    return found


def _source_matches(ctx, files):
    found = []
    for path in files:
        if not path.endswith(SOURCE_SUFFIXES):
            continue
        text, _ = ctx.read_text(path, core.MAX_SOURCE_BYTES)
        if text is None:
            continue
        masked = core.mask_strings(core.strip_comments(text))
        for pattern, lookup, rule in ((IMPORT, indicator_for_import, "source-import"),
                                      (ANNOTATION, _indicator_for_annotation,
                                       "source-annotation")):
            for match in pattern.finditer(masked):
                indicator = lookup(match.group(1))
                if indicator:
                    found.append((indicator, core.evidence(
                        path, core.line_of(text, match.start(1)), rule)))
    return found


def _sources(ctx, directory, other_dirs):
    """(files, reason): the files below <directory>/src, and the reason when
    the search was incomplete."""
    src = core.join(directory, "src")
    kind = ctx.kind(src)
    if kind == "link":
        ctx.note_link(src)
        return [], "symbolic-link"
    if kind == "unreadable":
        return [], "unreadable"
    if kind != "dir":
        return [], ""
    exclude = [d for d in other_dirs if d and d != directory]
    files = ctx.walk(src, exclude=exclude)
    return list(files), files.problem


def _absence_reason(module, build_script):
    """The unknown reason of a category without matches, or "" when an
    absence may be claimed."""
    module_type = build_script["type"]
    if module_type["status"] == "unknown":
        return module_type["reason"]
    if module["buildFile"]["status"] != "detected":
        return "file-missing"
    return ""


def _indicator_set(matches, reason):
    if matches:
        items = [{"id": indicator, "evidence": core.observation(
            "detected", evidence=matches[indicator])["evidence"]}
            for indicator in sorted(matches)]
        return {"status": "detected", "reason": "", "items": items[:core.MAX_ITEMS]}
    if reason:
        return {"status": "unknown", "reason": reason, "items": []}
    return {"status": "not-detected", "reason": "no-known-indicator", "items": []}


def discover_indicators(ctx, module, other_dirs, catalog, build_script):
    """The `indicators` object of one module from discover_settings.

    other_dirs holds the directories of every other module, catalog is the
    index returned by discovery_build.discover_version_catalog and
    build_script the module's `buildScript` from discover_build_script.
    """
    found = []
    reason = _absence_reason(module, build_script)
    if module["buildFile"]["status"] == "detected" and build_script["dsl"]["status"] == "detected":
        found += _build_script_matches(ctx, module["buildFile"]["value"], catalog)
        found += _plugin_matches(build_script["plugins"])
    directory = module["directory"]
    directory_kind = ctx.kind(directory) if directory else None
    if directory_kind == "dir":
        files, incomplete = _sources(ctx, directory, other_dirs)
        found += _source_matches(ctx, files)
        reason = reason or incomplete
    elif not reason:
        reason = "unreadable" if directory_kind == "unreadable" else "module-directory-missing"
    grouped = {category: {} for category in CATEGORIES}
    for indicator, proof in found:
        grouped[CATEGORY_OF[indicator]].setdefault(indicator, []).append(proof)
    return {category: _indicator_set(grouped[category], reason) for category in CATEGORIES}
