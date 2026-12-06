"""Read-only core of static project discovery.

A Context reads one inspected root and nothing outside it. Every path
component is checked with lstat and a symbolic link is never followed, read
or descended. Only regular files are read, as strict UTF-8, within a size
limit. Walks have a depth and an entry limit. Problems become findings.

The helpers build the evidence, observation and count observation objects of
schemas/project-profile.v1.schema.json and enforce their status rules.

Static only: this module starts no process, evaluates no text, reads no
environment variable and opens no network connection. Standard library only.
"""

import os
import re
import stat
from pathlib import Path

SCHEMA_VERSION = 1
TOOL = "aat inspect"
STATUSES = ("detected", "not-detected", "unknown")
SEVERITIES = ("unsupported", "warning", "info")
ENVIRONMENT_SUPPORT = ("supported", "unsupported", "unverified", "unknown")
PROFILE_SUPPORT = ("supported", "partial", "unsupported")
TEST_SOURCE_KINDS = ("unit", "instrumented", "fixtures")

MAX_SCRIPT_BYTES = 1048576
MAX_SOURCE_BYTES = 262144
MAX_WALK_ENTRIES = 20000
MAX_DEPTH = 12
MAX_EVIDENCE = 5
MAX_ITEMS = 500

SKIPPED_NAMES = ("build", "node_modules")
REASON = re.compile(r"^[a-z0-9-]{0,64}$")
CODE = re.compile(r"^[a-z][a-z0-9-]{0,63}$")
UNUSUAL_NAME = re.compile(r"[\x00-\x1f\x7f\\]")

READ_FINDINGS = {
    "symbolic-link": ("symbolic-link-skipped", "info",
                      "A symbolic link was found and not followed."),
    "file-too-large": ("file-too-large", "warning",
                       "The file is larger than the read limit and was not read."),
    "not-utf8": ("not-utf8", "warning", "The file is not valid UTF-8 and was not used."),
    "unreadable": ("unreadable-file", "warning", "The file could not be read."),
}


def join(*parts):
    """Join relative POSIX paths; "." parts add no prefix."""
    kept = [p for p in parts if p not in ("", ".")]
    return "/".join(kept) or "."


def skipped_name(name):
    """True for names a search or walk does not enter."""
    return name.startswith(".") or name in SKIPPED_NAMES


class Walk(list):
    """Sorted relative file paths; limited is True when a limit cut the walk."""

    def __init__(self, paths=(), limited=False):
        super().__init__(paths)
        self.limited = limited


class Context:
    """Read-only access to one inspected root."""

    def __init__(self, root):
        self.root = Path(root).resolve()
        self.findings = []
        self.files_read = 0
        self.limit_reached = False
        self._texts = {}
        self._finding_keys = set()

    def _parts(self, rel):
        if not isinstance(rel, str) or rel.startswith("/") or "\\" in rel:
            raise ValueError("not a relative path: %r" % (rel,))
        parts = [p for p in rel.split("/") if p not in ("", ".")]
        if ".." in parts:
            raise ValueError("path leaves the root: %r" % (rel,))
        return parts

    def _lstat(self, rel):
        """lstat of rel, or None; ("link", None) when a component is a link."""
        current = self.root
        result = None
        for part in self._parts(rel) or [None]:
            if part is not None:
                current = current / part
            try:
                result = os.lstat(current)
            except OSError:
                return None, None
            if stat.S_ISLNK(result.st_mode):
                return "link", None
        return None, result

    def kind(self, rel):
        """"file", "dir", "link", "other" or None, never following a link."""
        link, result = self._lstat(rel)
        if link:
            return link
        if result is None:
            return None
        if stat.S_ISREG(result.st_mode):
            return "file"
        if stat.S_ISDIR(result.st_mode):
            return "dir"
        return "other"

    def add_finding(self, code, severity, path, line, message):
        """Append a finding once; an identical finding is not repeated."""
        item = finding(code, severity, path, line, message)
        key = (code, severity, path, line, message)
        if key not in self._finding_keys:
            self._finding_keys.add(key)
            self.findings.append(item)

    def note_link(self, rel):
        """Record that a symbolic link at rel was not followed."""
        code, severity, message = READ_FINDINGS["symbolic-link"]
        self.add_finding(code, severity, rel, 0, message)

    def note_limit(self, rel, message):
        self.limit_reached = True
        self.add_finding("limit-reached", "warning", rel, 0, message)

    def read_text(self, rel, max_bytes):
        """(text, "") or (None, reason); see the module docstring."""
        rel = join(*self._parts(rel))
        if rel not in self._texts:
            text, reason = self._read(rel, max_bytes)
            if reason in READ_FINDINGS:
                code, severity, message = READ_FINDINGS[reason]
                self.add_finding(code, severity, rel, 0, message)
            self._texts[rel] = (text, reason)
        return self._texts[rel]

    def _read(self, rel, max_bytes):
        link, result = self._lstat(rel)
        if link:
            return None, "symbolic-link"
        if result is None:
            return None, "file-missing"
        if not stat.S_ISREG(result.st_mode):
            return None, "not-regular-file"
        if result.st_size > max_bytes:
            return None, "file-too-large"
        flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
        try:
            descriptor = os.open(self.root / rel, flags)
        except OSError:
            return None, "unreadable"
        self.files_read += 1
        try:
            with os.fdopen(descriptor, "rb") as handle:
                if not stat.S_ISREG(os.fstat(handle.fileno()).st_mode):
                    return None, "not-regular-file"
                data = handle.read(max_bytes + 1)
        except OSError:
            return None, "unreadable"
        if len(data) > max_bytes:
            return None, "file-too-large"
        try:
            text = data.decode("utf-8-sig")
        except UnicodeDecodeError:
            return None, "not-utf8"
        return text.replace("\r\n", "\n").replace("\r", "\n"), ""

    def entries(self, rel_dir):
        """Sorted (name, kind) of the entries directly in a directory.

        Links are listed with kind "link" and never followed. Names that are
        not valid UTF-8 or hold a control character or a backslash are left
        out, with one unusual-file-name finding for the directory.
        """
        rel_dir = join(*self._parts(rel_dir))
        if self.kind(rel_dir) != "dir":
            return []
        try:
            names = os.listdir(self.root / rel_dir)
        except OSError:
            return []
        listed = []
        unusual = False
        for name in sorted(names):
            try:
                name.encode("utf-8")
            except UnicodeEncodeError:
                unusual = True
                continue
            if UNUSUAL_NAME.search(name):
                unusual = True
                continue
            listed.append((name, self.kind(join(rel_dir, name))))
        if unusual:
            self.add_finding("unusual-file-name", "info", rel_dir, 0,
                             "Entries with unusual names were skipped.")
        return listed

    def walk(self, rel_dir, exclude=()):
        """Sorted relative file paths below rel_dir.

        Skips names that start with "." and the names in SKIPPED_NAMES, does
        not enter the relative directories in exclude, records and does not
        follow links, stops below MAX_DEPTH levels and after MAX_WALK_ENTRIES
        entries. A cut sets limited, limit_reached and one limit-reached
        finding at rel_dir.
        """
        rel_dir = join(*self._parts(rel_dir))
        excluded = {join(*self._parts(e)) for e in exclude}
        limit = MAX_WALK_ENTRIES
        files = []
        seen = 0
        limited = False
        pending = [(rel_dir, 0)]
        while pending:
            directory, depth = pending.pop()
            below = []
            for name, kind in self.entries(directory):
                if skipped_name(name):
                    continue
                seen += 1
                if seen > limit:
                    limited = True
                    pending = []
                    break
                rel = join(directory, name)
                if kind == "link":
                    self.note_link(rel)
                elif kind == "file":
                    files.append(rel)
                elif kind == "dir" and rel not in excluded:
                    if depth + 1 >= MAX_DEPTH:
                        limited = True
                    else:
                        below.append((rel, depth + 1))
            pending.extend(reversed(below))
        if limited:
            self.note_limit(rel_dir, "A walk limit was reached; the search is incomplete.")
        return Walk(sorted(files), limited)


def evidence(path, line, rule):
    if not path or path.startswith("/") or not isinstance(line, int) or line < 0:
        raise ValueError("bad evidence location: %r %r" % (path, line))
    if not CODE.match(rule):
        raise ValueError("bad rule: %r" % (rule,))
    return {"path": path, "line": line, "rule": rule}


def _evidence_list(items):
    unique = {(e["path"], e["line"], e["rule"]) for e in items}
    return [evidence(*key) for key in sorted(unique)[:MAX_EVIDENCE]]


def _check_status(status, reason, evidence_list):
    if status not in STATUSES:
        raise ValueError("unknown status: %r" % (status,))
    if not REASON.match(reason):
        raise ValueError("bad reason: %r" % (reason,))
    if status == "detected" and (reason or not evidence_list):
        raise ValueError("detected needs evidence and no reason")
    if status != "detected" and not reason:
        raise ValueError("%s needs a reason" % status)


def observation(status, value="", reason="", evidence=()):
    """An observation object; raises ValueError when the status rules break."""
    items = _evidence_list(evidence)
    _check_status(status, reason, items)
    if not isinstance(value, str) or (status != "detected" and value):
        raise ValueError("%s takes no value" % status)
    return {"status": status, "value": value, "reason": reason, "evidence": items}


def count_observation(status, file_count=0, reason="", evidence=()):
    """A count observation; file_count is above 0 exactly when detected."""
    items = _evidence_list(evidence)
    _check_status(status, reason, items)
    if not isinstance(file_count, int) or (file_count > 0) != (status == "detected"):
        raise ValueError("file count does not match the status")
    return {"status": status, "fileCount": file_count, "reason": reason, "evidence": items}


def finding(code, severity, path, line, message):
    """A finding object; raises ValueError for a bad code, severity or place."""
    if not isinstance(code, str) or not CODE.match(code) or severity not in SEVERITIES:
        raise ValueError("bad finding: %r %r" % (code, severity))
    if (not isinstance(path, str) or not path or path.startswith("/")
            or not isinstance(line, int) or line < 0 or not message):
        raise ValueError("bad finding location or message")
    return {"code": code, "severity": severity, "path": path, "line": line,
            "message": message}


def sorted_findings(findings):
    return sorted(findings, key=lambda f: (f["path"], f["line"], f["code"], f["message"]))


# Text helpers for Gradle scripts. Build scripts are only ever read as text:
# comments are blanked, string literals are recognised, and blocks are found
# by brace matching. Kotlin nested block comments are not supported. An
# unterminated single-line string ends at the end of its line; an unterminated
# triple-quoted string or block comment runs to the end of the text.
_TOKEN = re.compile(
    r'"""[\s\S]*?(?:"""|\Z)'
    r"|'''[\s\S]*?(?:'''|\Z)"
    r'|"(?:\\.|[^"\\\n])*(?:"|(?=\n)|\Z)'
    r"|'(?:\\.|[^'\\\n])*(?:'|(?=\n)|\Z)"
    r"|//[^\n]*"
    r"|/\*[\s\S]*?(?:\*/|\Z)")
_SINGLE_LITERAL = re.compile(r'"((?:\\.|[^"\\\n])*)"|\'((?:\\.|[^\'\\\n])*)\'')
_TRIPLE_LITERAL = re.compile(r'"""([\s\S]*?)"""|\'\'\'([\s\S]*?)\'\'\'')
_ESCAPES = {"\\": "\\", '"': '"', "'": "'", "n": "\n", "t": "\t", "r": "\r", "b": "\b"}
_ESCAPE = re.compile(r"\\(.)", re.S)


def _tokens(text):
    """(start, end, is_comment) of every string literal and comment, in order."""
    for match in _TOKEN.finditer(text):
        yield match.start(), match.end(), match.group().startswith("/")


def string_spans(text):
    """(start, end) offsets of every string literal outside comments."""
    return [(start, end) for start, end, comment in _tokens(text) if not comment]


def strip_comments(text):
    """text with every comment outside a string literal replaced by spaces.

    The result has the same length and the same line breaks, so offsets and
    line numbers stay valid.
    """
    parts, last = [], 0
    for start, end, comment in _tokens(text):
        if comment:
            parts.append(text[last:start])
            parts.append(re.sub(r"[^\n]", " ", text[start:end]))
            last = end
    parts.append(text[last:])
    return "".join(parts)


def string_literal(token):
    """The content of one quoted literal with no "$" inside, else None.

    Single-line forms ("..." and '...') take backslash escapes; an unknown
    escape gives None. Triple-quoted forms are raw.
    """
    token = token.strip()
    triple = _TRIPLE_LITERAL.fullmatch(token)
    if triple:
        content = triple.group(1) if triple.group(1) is not None else triple.group(2)
    else:
        single = _SINGLE_LITERAL.fullmatch(token)
        if not single:
            return None
        raw = single.group(1) if single.group(1) is not None else single.group(2)
        if any(m.group(1) not in _ESCAPES for m in _ESCAPE.finditer(raw)):
            return None
        content = _ESCAPE.sub(lambda m: _ESCAPES[m.group(1)], raw)
    if "$" in content:
        return None
    return content


def mask_strings(text):
    """text with every string literal, quotes and line breaks included,
    replaced by spaces.

    The result has the same length, so a search on it finds code only, at
    the offsets of the original text; take line numbers from the original.
    """
    parts, last = [], 0
    for start, end in string_spans(text):
        parts.append(text[last:start])
        parts.append(" " * (end - start))
        last = end
    parts.append(text[last:])
    return "".join(parts)


def find_blocks(text, name):
    """(open, close) offsets of the braces of every `name {` block.

    The name must be a whole word directly followed by optional white space
    and "{"; `name(...) {` is not matched. Braces are counted outside string
    literals. An unclosed block gives close == len(text).
    """
    masked = mask_strings(text)
    blocks = []
    for match in re.finditer(r"(?<![\w$])%s\s*\{" % re.escape(name), masked):
        opening = match.end() - 1
        depth, close = 0, len(text)
        for index in range(opening, len(masked)):
            char = masked[index]
            if char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
                if depth == 0:
                    close = index
                    break
        blocks.append((opening, close))
    return blocks


def line_of(text, offset):
    """1-based line of offset in text."""
    return text.count("\n", 0, offset) + 1
