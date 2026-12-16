#!/usr/bin/env python3
"""Deterministic checks for the Dan Linter: line length (FE-02 / CS-02 / PY-11), alignment padding (GEN-12), decorative
comment padding (GEN-14), two blank lines between Python functions (PY-04), and CSS / SCSS class and ID naming (CSS-02)
and blank lines between entries (CSS-04), hardcoded colours (CSS-07), and lines worth checking against the
security and performance rules (SEC-, PERF-).

Usage:
  python check_lines.py --staged          check only the lines added in the staged diff
  python check_lines.py file1.cs file2.ts check every line of the given files

Line length is measured without leading indentation. Code lines over 120 characters are reported as "over 120"
(allowed only for a single unbreakable item) and over 130 as "over 130" (always split, except a long regex held in a
named constant). Markup lines (HTML, and JSX lines starting with "<") get 140 and 150 instead. Config files
(*.config.js, *.config.ts) are not length-checked. Lines that are probably exempt (SVG data, class lists, long text
or prompts) are labelled as such. Exemptions are for the reviewer to judge.
"""
import os
import re
import subprocess
import sys

EXTENSIONS = (".cs", ".ts", ".tsx", ".js", ".jsx", ".html", ".py", ".css", ".scss")
STYLESHEETS = (".css", ".scss")
# A class or ID name in a selector, skipping SCSS interpolation such as #{$name}
SELECTOR_NAME = re.compile(r"[.#](?!\{)(-?[A-Za-z_][\w-]*)")
# A hardcoded colour: hex (in a string, class, attribute or CSS value), or rgb() / rgba() / hsl() / hsla()
COLOUR = re.compile(r"(?<=['\"`\[(:,\s])#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b|\b(?:rgba?|hsla?)\(")
COLOUR_FILES = (".css", ".scss", ".js", ".jsx", ".ts", ".tsx", ".html")
# Lines that define the palette itself: CSS custom properties and SCSS variables
PALETTE_LINE = re.compile(r"^\s*(--[\w-]+|\$[\w-]+)\s*:")
CONSTANT_LINE = re.compile(r"^\s*(export\s+)?(const|let|var)\s+[A-Z][A-Z0-9_]*\s*=|^\s*[A-Z][A-Z0-9_]*\s*:")
# Lines worth checking against the security and performance rules: (pattern, file types, rule, what it is)
HINTS = [
    (re.compile(r"dangerouslySetInnerHTML|\[innerHTML\]|bypassSecurityTrust\w*|\.innerHTML\s*="),
     (".js", ".jsx", ".ts", ".tsx", ".html"), "SEC-04", "raw HTML"),
    (re.compile(r"(FromSqlRaw|ExecuteSqlRaw|SqlQueryRaw)\w*\s*\(\s*(\$\"|[^)]*\+)"), (".cs",), "SEC-01",
     "SQL built from strings"),
    (re.compile(r"\.Result\b|\.Wait\(\)|GetAwaiter\(\)\.GetResult\(\)"), (".cs",), "PERF-03", "blocking on async"),
    (re.compile(r"new HttpClient\s*\("), (".cs",), "PERF-04", "new HttpClient"),
    (re.compile(r"AllowAnyOrigin\s*\("), (".cs",), "SEC-08", "open CORS"),
    (re.compile(r"ServerCertificateCustomValidationCallback|verify\s*=\s*False"), (".cs", ".py"), "SEC-07",
     "certificate checks"),
    (re.compile(r"\b(MD5|SHA1)\b|hashlib\.(md5|sha1)|createHash\(['\"](md5|sha1)"), (".cs", ".py", ".js", ".ts"),
     "SEC-07", "weak hash"),
    (re.compile(r"[\"'`]http://(?!localhost|127\.0\.0\.1)"), (".cs", ".py", ".js", ".jsx", ".ts", ".tsx"), "SEC-07",
     "non-HTTPS address"),
    (re.compile(r"import _ from ['\"]lodash['\"]|from ['\"]moment['\"]|import \* as d3 "),
     (".js", ".jsx", ".ts", ".tsx"), "PERF-09", "whole-library import"),
]
TOP_LEVEL = re.compile(r"^(def |async def |class |if __name__ ?== ?)")
LIMIT, HARD_LIMIT = 120, 130
MARKUP_LIMIT, MARKUP_HARD_LIMIT = 140, 150
# Long content that is never split (FE-02): SVG data, class lists, and long text or prompts
LIKELY_EXEMPT = [(re.compile(r"\b(d|points|viewBox|transform)=\""), "SVG data"),
                 (re.compile(r"\b(className|class)=[\"'{`]"), "class list"),
                 (re.compile(r"[\"'`][^\"'`]{70,}[\"'`]?|>[^<>{}]{70,}(<|$)"), "long text or prompt")]
# A key or name followed by ":" or "=" and then two or more spaces, e.g. "pq:           value"
PADDING = re.compile(r"^\s*[\w\"'\]\)]+\s*(:|=)\s{2,}\S|\S\s{2,}(=|:)\s")
# A comment containing a run of four or more dashes, equals, asterisks, hashes or underscores
DECORATION = re.compile(r"^(//+|#|\*|/\*+|<!--)\s*.*([-=*#_~])\2{3,}")


def check_line(path, number, text, findings):
    content = text.rstrip("\r\n").lstrip(" \t\ufeff")
    if not content:
        return
    name = os.path.basename(path)
    markup = name.endswith(".html") or (name.endswith((".tsx", ".jsx")) and content.startswith(("<", "/>")))
    limit, hard_limit = (MARKUP_LIMIT, MARKUP_HARD_LIMIT) if markup else (LIMIT, HARD_LIMIT)
    if ".config." not in name and not name.endswith(STYLESHEETS) and len(content) > limit:
        label = f"over {hard_limit}" if len(content) > hard_limit else f"over {limit}"
        exempt = next((why for pattern, why in LIKELY_EXEMPT if pattern.search(content)), None)
        note = f", probably exempt: {exempt}" if exempt else ""
        findings.append(f"{path}:{number}: {label} ({len(content)} chars, indentation excluded{note})")
    if not content.startswith(("//", "/*", "*", "<!--")) and PADDING.search(text):
        findings.append(f"{path}:{number}: alignment padding (GEN-12)")
    if (name.endswith(COLOUR_FILES) and not name.startswith("tailwind.config") and ".spec." not in name
            and ".test." not in name and not PALETTE_LINE.match(content)
            and not content.startswith(("//", "/*", "*", "<!--")) and 'href="#' not in content):
        colours = [m.group(0) + (")" if m.group(0).endswith("(") else "") for m in COLOUR.finditer(content)]
        if colours:
            note = " (in a named constant: fine if this file is the shared palette)" if CONSTANT_LINE.match(content) else ""
            findings.append(f"{path}:{number}: hardcoded colour {', '.join(colours)} (CSS-07){note}")
    if not content.startswith(("//", "/*", "*", "#", "<!--")) and "re.compile(" not in content:
        for pattern, types, rule, what in HINTS:
            if name.endswith(types) and pattern.search(content):
                findings.append(f"{path}:{number}: worth checking against {rule} ({what})")
    if DECORATION.search(content) and not content.startswith("#!"):
        findings.append(f"{path}:{number}: decorative comment padding (GEN-14)")


def check_python_spacing(path, findings):
    """PY-04: two blank lines above each top-level def, class and the __main__ block, counted above any
    decorators or comments that belong to it."""
    with open(path, encoding="utf-8", errors="replace") as handle:
        lines = [line.rstrip("\r\n") for line in handle]
    for index, line in enumerate(lines):
        if not TOP_LEVEL.match(line):
            continue
        start = index
        while start > 0 and lines[start - 1].startswith(("@", "#")):
            start -= 1
        blanks, above = 0, start - 1
        while above >= 0 and not lines[above].strip():
            blanks, above = blanks + 1, above - 1
        if above >= 0 and blanks != 2:
            findings.append(f"{path}:{index + 1}: {blanks} blank line{'s' if blanks != 1 else ''} above, "
                            f"should be 2 (PY-04)")


def check_stylesheet(path, findings):
    """CSS-02: kebab-case class and ID names. CSS-04: a blank line between top-level entries."""
    with open(path, encoding="utf-8", errors="replace") as handle:
        lines = [line.rstrip("\r\n") for line in handle]
    in_comment = False
    for index, line in enumerate(lines):
        stripped = line.strip()
        if "/*" in stripped and "*/" not in stripped:
            in_comment = True
        if in_comment:
            in_comment = "*/" not in stripped
            continue
        if "{" not in stripped or stripped.startswith(("@", "//", "/*")):
            continue
        selector = stripped.split("{", 1)[0]
        names = [n for n in SELECTOR_NAME.findall(selector) if n != n.lower() or "_" in n]
        names += ["&" + m for m in re.findall(r"&(_[\w-]*)", selector)]
        if names:
            findings.append(f"{path}:{index + 1}: not kebab-case: {', '.join(sorted(set(names)))} (CSS-02)")
        if line[:1] not in (" ", "\t") and index > 0 and lines[index - 1].strip().endswith("}"):
            findings.append(f"{path}:{index + 1}: no blank line before this entry (CSS-04)")


def staged_lines():
    diff = subprocess.run(["git", "diff", "--cached", "-U0", "--diff-filter=ACMR"],
                          capture_output=True, text=True, check=True).stdout
    path, number = None, 0
    for line in diff.splitlines():
        if line.startswith("+++ "):
            name = line[4:].removeprefix("b/")
            path = name if name.endswith(EXTENSIONS) else None
        elif line.startswith("@@"):
            number = int(re.search(r"\+(\d+)", line).group(1))
        elif path and line.startswith("+"):
            yield path, number, line[1:]
            number += 1


def file_lines(paths):
    for path in paths:
        with open(path, encoding="utf-8", errors="replace") as handle:
            for number, text in enumerate(handle, start=1):
                yield path, number, text


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 1
    source = staged_lines() if args == ["--staged"] else file_lines(args)
    findings, whole_file = [], set()
    for path, number, text in source:
        check_line(path, number, text, findings)
        if path.endswith((".py",) + STYLESHEETS):
            whole_file.add(path)
    for path in sorted(whole_file):
        if os.path.exists(path):
            (check_python_spacing if path.endswith(".py") else check_stylesheet)(path, findings)
    print("\n".join(findings) if findings else "No findings.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
