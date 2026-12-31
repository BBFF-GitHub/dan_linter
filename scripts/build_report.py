#!/usr/bin/env python3
"""Build the Dan Linter report (HTML, then PDF) from a findings JSON file.

Usage:
  python build_report.py findings.json dan-linter-audit-2026-11-11-1006.pdf

Always writes an HTML report next to the PDF path, then converts it to PDF with the first tool it finds:
Microsoft Edge or Google Chrome (headless), then wkhtmltopdf. Page numbers go in the footer, and, when pypdf is
installed, in the contents too (the report is rendered twice to find them). Edge comes with Windows, so nothing needs
installing there. If no converter is found, the HTML report is kept and can be printed to PDF from a browser.

findings.json:
{
  "mode": "audit" or "commit",
  "repo": "MealPlanner", "scope": "src, tests, docs",
  "unit_tests": true,                  (false when the developer chose to leave unit test checks out)
  "docs": true,                        (false when the developer chose to leave docs / .md files out)
  "findings": [{"severity": "block" | "warn" | "suggest" | "pref", "rule": "CTRL-02", "title": "Short title",
                "file": "src/Api/Controllers/X.cs", "lines": "42-48", "location": "Delete()",
                "link": "vscode://file/C:/repos/x/src/Api/Controllers/X.cs:42",
                "description": "Text, with `code` in backticks", "fix": "Text, with `code` in backticks",
                "pr_comment": "Text to paste into the PR, exactly as it should read",
                "lines_now": 4, "lines_after": 2}],
  "second_look": [{"title": "...", "file": "...", "lines": "...", "location": "...", "link": "...",
                   "description": "...", "fix": "..."}],
  "not_checked": ["src/Web/src/style.css (no rules for this file type)"]
}
"link", "location" and "pr_comment" are optional. "lines_now" and "lines_after" are for CS-02 / FE-02 findings:
how many lines the code takes now, and how many it would take once condensed.

Give each place a rule is broken its own finding: findings for the same rule in the same file are merged here into
one block with a row per place. Counts, the verdict, the contents and the summary tables are all worked out here,
so they always match the findings.
"""
import base64
import glob
import html
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
import urllib.parse
from collections import Counter, OrderedDict
from datetime import datetime

# Bennett Technology brand: ink, muted text, green and orange (for rules and shapes only on white), small orange text,
# soft panel and dividers. The severity colours below are Dan's own and stay as they are.
INK, MUTED, GREEN, ORANGE, ORANGE_TEXT = "#050505", "#6B6B66", "#00A352", "#FF4D20", "#C93510"
PANEL, DIVIDER = "#F2F2F0", "#E2E1DC"
HEADING_FONT, BODY_FONT = '"Montserrat", Arial, sans-serif', '"Segoe UI", Arial, sans-serif'
CODE_FONT = 'Consolas, "Courier New", monospace'
RAG = {"block": "#C00000", "warn": "#ED7D31", "suggest": "#EA97FB", "pref": "#A6A6A6", "green": "#00B050"}
LEVELS = ("block", "warn", "suggest", "pref")
LABELS = {"block": "Block", "warn": "Warn", "suggest": "Suggest", "pref": "Pref"}
ORDER = {level: index for index, level in enumerate(LEVELS)}
CODE = {"file": INK, "lines": ORANGE_TEXT, "location": MUTED, "code": INK}
COMPANY = "Bennett Technology"
TAGLINE = "Dan Code is Neat Code, and Happy Dan means Happy Life!"
VERSION = "1.3.1"
FEEDBACK = "danbennett_227@outlook.com"
TEST_RULES = {"TEST-01", "TEST-02", "FE-05", "CTRL-04", "APP-01"}
# Security rules outside the SEC- range, which also count towards PEN Test Readiness
OTHER_SECURITY_RULES = {"GEN-01", "PY-06", "DOC-05"}
PEN_TEST = {"block": ("Likely to fail a PEN test", "Security Blocks would very likely be found and reported."),
            "warn": ("At risk in a PEN test", "No security Blocks, but security Warns a tester could find."),
            "green": ("Likely to pass a PEN test", "No security Blocks or Warns in the code reviewed.")}
# Does Dan approve? The photo and answer for each verdict colour
APPROVAL = {"green": ("happy_dan", "YES"), "suggest": ("suggest_dan", "MOSTLY"), "warn": ("warn_dan", "PARTIALLY"),
            "block": ("unhappy_dan", "NO")}

CSS = f"""
@page {{ size: A4; margin: 14mm 12mm 16mm 12mm;
  @bottom-right {{ content: "Page " counter(page) " of " counter(pages); font-family: {BODY_FONT}; font-size: 8pt;
    color: {MUTED}; }} }}
* {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; border-radius: 0; box-shadow: none; }}
body {{ font-family: {BODY_FONT}; font-size: 10pt; color: {INK}; margin: 24px; position: relative; }}
@media print {{ body {{ margin: 0; }} }}
.stripes {{ position: absolute; top: -24px; left: -24px; width: 52px; }}
@media print {{ .stripes {{ top: 0; left: 0; }} }}
.brand {{ display: flex; align-items: center; gap: 8px; margin: 0 0 18px 44px; }}
.brand img {{ height: 26px; }}
.brand span {{ font-family: {HEADING_FONT}; font-weight: bold; font-size: 11pt; }}
.cols {{ width: 100%; border-collapse: separate; }}
.cols > tbody > tr > td {{ width: 50%; vertical-align: top; border: none; padding: 0 12px 0 0; }}
.cols table {{ width: 100%; }}
.pg {{ color: {MUTED}; font-size: 8.5pt; }}
.nw {{ white-space: nowrap; }}
table.rules {{ width: 100%; table-layout: fixed; }}
table.perfile {{ width: 100%; table-layout: fixed; }}
table.perfile td {{ font-size: 8.5pt; line-height: 1.6; }}
.finding.multi {{ page-break-inside: auto; }}
.finding h4 {{ page-break-after: avoid; }}
.why {{ color: {MUTED}; font-size: 8.5pt; font-style: italic; margin: 0 0 4px 0; page-break-after: avoid; }}
table.rules td, table.rules th {{ font-size: 8.5pt; padding: 3px 6px; word-wrap: break-word; }}
table.rules .pr {{ padding: 0 4px; }}
.save {{ color: {INK}; font-weight: bold; }}
.request {{ color: {GREEN}; text-decoration: underline; font-weight: bold; }}
.pr {{ background: {PANEL}; border-left: 3px solid {ORANGE}; padding: 1px 6px; font-style: italic; }}
.dan {{ float: right; width: 130px; text-align: center; margin: 0 0 8px 16px; position: relative; z-index: 1; }}
.dan img {{ width: 120px; height: 120px; }}
.dan p {{ font-family: {HEADING_FONT}; font-size: 9pt; font-weight: bold; margin: 4px 0 0 0; }}
h1, h2, h3, h4, .verdict, th {{ font-family: {HEADING_FONT}; }}
h1 {{ color: {INK}; font-size: 22pt; margin: 0 0 4px 0; }}
h2 {{ color: {INK}; font-size: 14pt; margin: 44px 0 10px 0; padding-bottom: 4px;
      border-bottom: 2px solid {GREEN}; page-break-after: avoid; }}
h2.new-page {{ page-break-before: always; break-before: page; margin-top: 0; }}
h3 {{ font-size: 11.5pt; margin: 0 0 2px 0; }}
h4 {{ font-size: 10pt; margin: 10px 0 4px 0; }}
a {{ color: inherit; text-decoration: none; }}
a:hover {{ text-decoration: underline; }}
code {{ font-family: {CODE_FONT}; font-size: 9pt; color: {CODE["code"]}; background: {PANEL}; padding: 0 2px; }}
.sub {{ color: {MUTED}; font-size: 9pt; margin: 0; }}
.meta {{ margin-top: 12px; }}
.request-line {{ margin-top: 4px; }}
.dot {{ font-size: 1.25em; }}
.verdict {{ font-size: 15pt; font-weight: bold; margin: 14px 0 4px 0; }}
.counts span {{ margin-right: 18px; }}
.note {{ background: {PANEL}; border-left: 3px solid {GREEN}; padding: 6px 10px; margin: 8px 0; font-size: 9pt; }}
.file {{ font-family: {CODE_FONT}; color: {CODE["file"]}; font-weight: bold; }}
.lines {{ font-family: {CODE_FONT}; color: {CODE["lines"]}; }}
.loc {{ font-family: {CODE_FONT}; color: {CODE["location"]}; }}
.path {{ color: {MUTED}; font-size: 8.5pt; font-family: {CODE_FONT}; }}
.top {{ font-family: {BODY_FONT}; font-size: 8.5pt; color: {MUTED}; font-weight: normal; margin-left: 10px; }}
table {{ border-collapse: collapse; margin: 4px 0 10px 0; }}
th {{ text-align: left; background: {INK}; color: #FFFFFF; padding: 4px 10px 4px 6px; font-size: 9pt; }}
td {{ border-bottom: 1px solid {DIVIDER}; padding: 3px 10px 3px 6px; vertical-align: top; font-size: 9pt; }}
td.n {{ text-align: right; }}
thead {{ display: table-header-group; }}
tr, .finding {{ page-break-inside: avoid; }}
.finding {{ margin: 6px 0 10px 14px; }}
.finding ul {{ margin: 2px 0 0 0; padding-left: 18px; }}
.toc ol {{ margin: 4px 0; }}
.toc li {{ margin: 2px 0; }}
.filehead {{ page-break-after: avoid; border-top: 1px solid {DIVIDER}; margin-top: 22px; padding-top: 12px; }}
.folder {{ font-family: {CODE_FONT}; color: {MUTED}; font-weight: bold; margin: 30px 0 0 0; page-break-after: avoid; }}
.footer {{ color: {MUTED}; font-size: 8.5pt; margin-top: 28px; border-top: 2px solid {GREEN}; padding-top: 6px; }}
"""


def rule_names():
    """Rule names from the rule index in SKILL.md, so the report always matches the skill."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "SKILL.md")
    names = {}
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            match = re.match(r"\|\s*([A-Z]+-\d+)\s*\|\s*([^|]+?)\s*\|", line)
            if match:
                names[match.group(1)] = match.group(2).replace("`", "")
    return names


def rule_whys():
    """Each rule's "Why it matters" line from the rule files, so the report explains every rule it reports."""
    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "references")
    whys, rule = {}, None
    for path in sorted(glob.glob(os.path.join(folder, "*.md"))):
        for line in open(path, encoding="utf-8"):
            heading = re.match(r"## ([A-Z]+-\d+) ", line)
            if heading:
                rule = heading.group(1)
            elif rule and line.startswith("**Why it matters:**"):
                whys[rule] = line.split("**Why it matters:**", 1)[1].strip()

    return whys


def esc(text):
    """Escape text and show anything in `backticks` as code."""
    parts = re.split(r"`([^`]+)`", str(text or ""))
    return "".join(f"<code>{html.escape(p)}</code>" if i % 2 else html.escape(p) for i, p in enumerate(parts))


def dot(severity, size=None):
    style = f"color:{RAG[severity]}" + (f";font-size:{size}" if size else "")
    return f"<span class='dot' style='{style}'>&#9679;</span>"


def slug(text):
    return "f-" + re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def lines_link(entry):
    text = f"<span class='lines'>{html.escape(str(entry.get('lines', '')))}</span>"
    if entry.get("link"):
        text = f"<a href='{html.escape(entry['link'], quote=True)}'>{text}</a>"
    return text


def verdict_for(counts, mode):
    if counts["block"]:
        return "block", "Not ready to commit" if mode == "commit" else "Blocks to fix"
    if counts["warn"]:
        return "warn", "Changes needed before committing" if mode == "commit" else "No Blocks, but Warns to fix"
    if counts["suggest"]:
        return "suggest", "Ready to commit, with suggestions" if mode == "commit" else "Suggestions to consider"
    return "green", "Ready to commit" if mode == "commit" else "All good"


def worst(counter):
    return next((level for level in LEVELS if counter[level]), "green")


def pr(finding):
    """A PR comment, shown exactly as it is posted or pasted: tier first, no backtick formatting."""
    text = f"[{finding['severity'].upper()}] {finding['pr_comment']}"
    return f"<span class='pr'>{html.escape(text)}</span>"


def feature_request_link(report):
    """A link that opens a drafted feature request email to Dan."""
    subject = "Dan Linter feature request: <short summary>"
    body = (f"Dan Linter version: {VERSION}\nRepo: {report.get('repo', '')}\n\nWhat I would like changed or added:\n\n"
            "Why:\n\nRule ID (if it is about an existing rule):\n\nExample code:\n")
    href = f"mailto:{FEEDBACK}?" + urllib.parse.urlencode({"subject": subject, "body": body}, quote_via=urllib.parse.quote)
    return f"<a class='request' href='{html.escape(href, quote=True)}'>Raise new Feature Request for Linter</a>"


def pen_test_box(findings):
    """An indication of how the code would fare in a penetration test, from the security findings alone."""
    security = [f for f in findings if f["rule"].startswith("SEC-") or f["rule"] in OTHER_SECURITY_RULES]
    counts = Counter(f["severity"] for f in security)
    level = "block" if counts["block"] else "warn" if counts["warn"] else "green"
    title, detail = PEN_TEST[level]
    tally = ", ".join(f"{counts[s]} {LABELS[s]}" for s in LEVELS if counts[s]) or "none"
    return (f"<p class='note'><b>PEN Test Readiness:</b> {dot(level)} <b style='color:{RAG[level]}'>{title}</b><br>"
            f"{detail}<br>Security findings: {tally}. <i>An indication from reviewing the code only; it does not replace "
            f"a penetration test.</i></p>")


def asset(name):
    """An image from the skill's assets folder as a data URI, so the report is a single self-contained file."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", f"{name}.png")
    if not os.path.exists(path):
        return ""
    with open(path, "rb") as handle:
        return "data:image/png;base64," + base64.b64encode(handle.read()).decode("ascii")


def brand_header():
    """The Bennett Technology corner stripes and B mark, with the company name beside it."""
    stripes, mark = asset("bennett_stripes"), asset("bennett_b_mark")
    stripes_html = f"<img class='stripes' src='{stripes}' alt=''>" if stripes else ""
    mark_html = f"<img src='{mark}' alt='B'>" if mark else ""

    return f"{stripes_html}<div class='brand'>{mark_html}<span>{COMPANY}</span></div>"


def approval(verdict_colour):
    name, answer = APPROVAL[verdict_colour]
    image = asset(name)
    if not image:
        return ""
    return (f"<div class='dan'><img src='{image}' alt='{name}'>"
            f"<p>Does Dan approve? <span style='color:{RAG[verdict_colour]}'>{answer}</span></p></div>")


def group_anchor(path, rule):
    """Anchor for one rule's findings within one file, so Rules per file can link straight to them."""
    return f"{slug(path)}--{rule.lower()}"


def single_finding(f, names, head_attr=""):
    heading = f"{dot(f['severity'])} <code>{html.escape(f['rule'])}</code> - {esc(f.get('title'))}"
    where = f"lines {lines_link(f)}" if f.get("lines") else ""
    if f.get("location"):
        where += f", in <span class='loc'>{html.escape(f['location'])}</span>"
    size = f"<li><b>Size:</b> {size_text(f)}</li>" if has_size(f) else ""
    comment = f"<li><b>PR comment to add:</b> {pr(f)}</li>" if f.get("pr_comment") else ""
    return (f"<div class='finding'><h4{head_attr}>{heading}</h4><ul><li><b>Lines affected:</b> {where}</li>{size}"
            f"<li><b>Description:</b> {esc(f.get('description'))}</li>{comment}<li><b>Fix:</b> {esc(f.get('fix'))}</li>"
            f"</ul></div>")


def size_note(items):
    if not any(has_size(f) for f in items):
        return ""
    return f" | line length fixes {change_text(saving(items), short=True)}"


def change_text(saved, short=False):
    if saved >= 0:
        return f"{'saves' if short else 'save'} <span class='save'>{saved} line{'s' if saved != 1 else ''}</span>"
    return f"{'adds' if short else 'add'} <span class='save'>{-saved} line{'s' if saved != -1 else ''}</span>"


def has_size(f):
    return isinstance(f.get("lines_now"), int) and isinstance(f.get("lines_after"), int)


def size_text(f):
    now, after = f["lines_now"], f["lines_after"]
    verb = "condensed to" if after < now else "split into" if after > now else "kept at"
    return (f"currently {now} line{'s' if now != 1 else ''} of code &rarr; can be {verb} "
            f"<span class='save'>{after} line{'s' if after != 1 else ''}</span>")


def saving(items):
    return sum(f["lines_now"] - f["lines_after"] for f in items if has_size(f))


def merged_findings(group, names, head_attr=""):
    """One table for a rule broken in several places in a file. Fixed column widths keep rows short, and a PR
    comment or fix shared by neighbouring rows is shown once, spanning those rows."""
    first = group[0]
    rule = first["rule"]
    heading = (f"{dot(first['severity'])} <code>{html.escape(rule)}</code> - "
               f"{esc(names.get(rule, first.get('title')))} ({len(group)})")
    group = sorted(group, key=first_line)
    show_size = any(has_size(f) for f in group)
    widths = [13, 10, 29, 24, 24] if show_size else [14, 0, 34, 26, 26]
    titles = ["Lines", "# before vs after", "Description", "PR comment to add", "Fix"]
    cols = "".join(f"<col style='width:{w}%'>" for w in widths if w)
    head = "<tr>" + "".join(f"<th>{t}</th>" for t, w in zip(titles, widths) if w) + "</tr>"

    def spans(key):
        """Row spans for runs of identical values in a column: the first row of a run gets its length, the rest 0."""
        result, index = [0] * len(group), 0
        while index < len(group):
            end = index
            while end + 1 < len(group) and group[end + 1].get(key, "") == group[index].get(key, ""):
                end += 1
            result[index] = end - index + 1
            index = end + 1
        return result

    comment_spans, fix_spans = spans("pr_comment"), spans("fix")
    rows = []
    for index, f in enumerate(group):
        where = lines_link(f)
        if f.get("location"):
            where += f"<br><span class='loc'>{html.escape(f['location'])}</span>"
        cells = [f"<td>{where}</td>"]
        if show_size:
            cells.append(f"<td>{f['lines_now']} &rarr; <span class='save'>{f['lines_after']}</span></td>"
                         if has_size(f) else "<td></td>")
        cells.append(f"<td>{esc(f.get('description'))}</td>")
        for key, span, render in (("pr_comment", comment_spans, pr), ("fix", fix_spans, esc)):
            if span[index]:
                rowspan = f" rowspan='{span[index]}'" if span[index] > 1 else ""
                value = (pr(f) if key == "pr_comment" else render(f[key])) if f.get(key) else ""
                cells.append(f"<td{rowspan}>{value}</td>")
        rows.append("<tr>" + "".join(cells) + "</tr>")
    return (f"<div class='finding multi'><h4{head_attr}>{heading}</h4><table class='rules'><colgroup>{cols}</colgroup>"
            f"<thead>{head}</thead><tbody>{''.join(rows)}</tbody></table></div>")


def path_key(path):
    """Folder hierarchy order: a folder's own files first, then its subfolders, all sorted case-insensitively."""
    folder, name = os.path.split(path.replace("\\", "/"))
    return tuple(part.lower() for part in folder.split("/") if part), name.lower()


def first_line(f):
    match = re.search(r"\d+", str(f.get("lines", "")))
    return int(match.group()) if match else 0


def two_columns(head, rows):
    """Split a long summary table into two side-by-side halves, to use the full page width."""
    if len(rows) < 8:
        return f"<table><thead>{head}</thead><tbody>{''.join(rows)}</tbody></table>"
    half = (len(rows) + 1) // 2
    return ("<table class='cols'><tr>" + "".join(
        f"<td><table><thead>{head}</thead><tbody>{''.join(part)}</tbody></table></td>"
        for part in (rows[:half], rows[half:])) + "</tr></table>")


def build_html(report, markers=False, pages=None):
    names, whys = rule_names(), rule_whys()
    findings = report.get("findings", [])

    def target(anchor):
        """An anchor id, plus an invisible marker the wkhtmltopdf fallback uses to rebuild internal links."""
        mark = f"<span style='color:#FFFFFF;font-size:2px'>@@{anchor}@@</span>" if markers else ""
        return f"id='{anchor}'", mark

    def page(anchor, prefix=""):
        """The page an anchor lands on, once known. A same-width placeholder keeps the first render's layout."""
        if pages is None:
            return ""
        number = pages.get(anchor)
        text = f"{prefix}p.&nbsp;{number + 1}" if number is not None else f"{prefix}p.&nbsp;00"
        style = "" if number is not None else " style='color:#FFFFFF'"
        return f" <span class='pg'{style}>{text}</span>"
    mode = report.get("mode", "commit")
    counts = Counter(f["severity"] for f in findings)
    verdict = verdict_for(counts, mode)

    by_file = OrderedDict()
    for f in sorted(findings, key=lambda x: path_key(x["file"])):
        by_file.setdefault(f["file"], []).append(f)
    file_counts = {name: Counter(f["severity"] for f in items) for name, items in by_file.items()}
    by_rule = {}
    for f in findings:
        entry = by_rule.setdefault(f["rule"], {"severity": f["severity"], "count": 0, "files": Counter()})
        entry["count"] += 1
        entry["files"][f["file"]] += 1
        # A rule can be graded differently case by case (e.g. CSS-05): summaries show its most serious grade
        if ORDER[f["severity"]] < ORDER[entry["severity"]]:
            entry["severity"] = f["severity"]
    rule_order = sorted(by_rule, key=lambda rule: (ORDER[by_rule[rule]["severity"]], -by_rule[rule]["count"], rule))

    title = "Dan Linter " + ("audit" if mode == "audit" else "report")
    out = [f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>{title}</title><style>{CSS}</style></head>"
           f"<body><a id='top'></a>{approval(verdict[0])}{brand_header()}<h1>{title}{target('top')[1]}</h1>"
           f"<p class='sub'><i>{html.escape(TAGLINE)}</i></p>"
           f"<p class='sub meta'>{html.escape(report.get('repo', ''))} | Scope: {html.escape(report.get('scope', ''))} | "
           f"{datetime.now():%d %B %Y, %H:%M}</p><p class='sub request-line'>{feature_request_link(report)}</p>",
           f"<p class='verdict'>{dot(verdict[0], '1.4em')} {verdict[1]}</p><p class='counts'>"
           + "".join(f"<span>{dot(s)} {counts[s]} {LABELS[s]}</span>" for s in LEVELS)
           + f"<span>{len(by_file)} file{'s' if len(by_file) != 1 else ''} with findings</span></p>"]
    out.append(pen_test_box(findings))
    saved = saving(findings)
    if any(has_size(f) for f in findings):
        out.append(f"<p class='note'>Fixing the line length findings (CS-02, FE-02, PY-11) would {change_text(saved)} of code "
                   f"(after allowing for long lines that need splitting).</p>")
    if report.get("docs") is False:
        out.append("<p class='note'>Docs and Markdown files were left out of this run, at the developer's request.</p>")
    if report.get("unit_tests") is False:
        out.append("<p class='note'>Unit test checks (" + ", ".join(sorted(TEST_RULES))
                   + ") were left out of this run, at the developer's request.</p>")

    sections = [("summary-file", "Summary by file"), ("summary-rule", "Summary by rule"),
                ("rules-per-file", "Rules per file"), ("findings", "Findings by file")]
    if report.get("second_look"):
        sections.append(("second-look", "Worth a second look"))
    if report.get("not_checked"):
        sections.append(("not-checked", "Not checked"))
    if findings:
        toc = ["<div class='toc'><h2>Contents</h2><ol>"]
        for anchor, label in sections:
            toc.append(f"<li><a href='#{anchor}'>{label}</a>{page(anchor)}")
            if anchor == "findings":
                folders = OrderedDict()
                for name in by_file:
                    folders.setdefault(os.path.dirname(name) or "(repo root)", []).append(name)
                toc.append("<ul style='list-style:none;padding-left:14px'>" + "".join(
                    f"<li><span class='path'>{html.escape(folder)}/</span><br>" + " &nbsp; ".join(
                        f"<a href='#{slug(name)}'>{dot(worst(file_counts[name]))}&nbsp;<span class='file'>"
                        f"{html.escape(os.path.basename(name))}</span></a>{page(slug(name))}" for name in names_in)
                    + "</li>"
                    for folder, names_in in folders.items()) + "</ul>")
            toc.append("</li>")
        out.append("".join(toc) + "</ol></div>")

        rows = sorted(by_file, key=lambda n: tuple(-file_counts[n][level] for level in LEVELS) + (n,))
        attr, mark = target("summary-file")
        head = "<tr><th>File</th>" + "".join(f"<th>{LABELS[level]}</th>" for level in LEVELS) + "<th></th></tr>"
        cells = []
        for name in rows:
            c = file_counts[name]
            cells.append(f"<tr><td><a href='#{slug(name)}'><span class='file'>{html.escape(os.path.basename(name))}"
                         f"</span></a><br><span class='path'>{html.escape(os.path.dirname(name))}</span></td>"
                         + "".join(f"<td class='n'>{c[level]}</td>" for level in LEVELS) +
                         f"<td>{dot(worst(c))}</td></tr>")
        out.append(f"<h2 {attr}>Summary by file{mark}</h2>" + two_columns(head, cells))

        attr, mark = target("summary-rule")
        head = "<tr><th></th><th>Rule</th><th>Name</th><th>Found</th><th>Files</th></tr>"
        cells = []
        for rule in rule_order:
            entry = by_rule[rule]
            cells.append(f"<tr><td>{dot(entry['severity'])}</td><td><a href='#r-{rule.lower()}'><code>"
                         f"{html.escape(rule)}</code></a></td>"
                         f"<td>{html.escape(names.get(rule, ''))}</td><td class='n'>{entry['count']}</td>"
                         f"<td class='n'>{len(entry['files'])}</td></tr>")
        out.append(f"<h2 {attr}>Summary by rule{mark}</h2>" + two_columns(head, cells))

        attr, mark = target("rules-per-file")
        rows = []
        for rule in rule_order:
            entry = by_rule[rule]
            rule_attr, rule_mark = target(f"r-{rule.lower()}")
            files = " &nbsp;&nbsp; ".join(
                f"<span class='nw'><a href='#{group_anchor(name, rule)}'><span class='file'>"
                f"{html.escape(os.path.basename(name))}</span></a> ({count}){page(group_anchor(name, rule))}</span> "
                for name, count in sorted(entry["files"].items(), key=lambda item: path_key(item[0])))
            rows.append(f"<tr {rule_attr}><td>{dot(entry['severity'])} <code>{html.escape(rule)}</code>{rule_mark} "
                        f"({entry['count']})<br><span class='path'>{html.escape(names.get(rule, ''))}</span></td>"
                        f"<td>{files}</td></tr>")
        out.append(f"<h2 {attr}>Rules per file{mark}</h2><p class='sub'>Every file each rule was found in, with how many "
                   f"times. Click a file to go straight to that rule's findings in it.</p><table class='perfile'>"
                   f"<colgroup><col style='width:24%'><col style='width:76%'></colgroup><thead><tr><th>Rule</th>"
                   f"<th>Files</th></tr></thead><tbody>{''.join(rows)}</tbody></table>")

        attr, mark = target("findings")
        out.append(f"<h2 class='new-page' {attr}>Findings by file{mark}</h2>")
        current_folder = None
        for name, items in by_file.items():
            c = file_counts[name]
            folder = os.path.dirname(name) or "(repo root)"
            if folder != current_folder:
                out.append(f"<p class='folder'>{html.escape(folder)}/</p>")
                current_folder = folder
            attr, mark = target(slug(name))
            out.append(f"<div class='filehead'><h3 {attr}>{dot(worst(c))} <span class='file'>"
                       f"{html.escape(os.path.basename(name))}</span>{mark} <a class='top' href='#top'>back to top</a>"
                       f"</h3><p class='path'>{html.escape(name)} | "
                       + ", ".join(f"{c[level]} {LABELS[level]}" for level in LEVELS) + f"{size_note(items)}</p></div>")
            groups, anchored = OrderedDict(), set()
            for f in sorted(items, key=lambda x: (ORDER[x["severity"]], x["rule"], first_line(x))):
                groups.setdefault((f["severity"], f["rule"]), []).append(f)
            for group in groups.values():
                anchor = group_anchor(name, group[0]["rule"])
                head_attr, head_mark = target(anchor) if anchor not in anchored else ("", "")
                head_attr = f" {head_attr}" if head_attr else ""
                anchored.add(anchor)
                block = (single_finding(group[0], names, head_attr) if len(group) == 1
                         else merged_findings(group, names, head_attr))
                why = whys.get(group[0]["rule"])
                why_html = f"<p class='why'><b>Why it matters:</b> {esc(why)}</p>" if why else ""
                out.append(block.replace("</h4>", f"{head_mark}</h4>{why_html}", 1))
    else:
        out.append("<p>Nothing to fix. Dan would approve!</p>")

    if report.get("second_look"):
        attr, mark = target("second-look")
        out.append(f"<h2 {attr}>Worth a second look{mark}</h2>")
        for f in report["second_look"]:
            where = f"<span class='file'>{html.escape(f['file'])}</span>, lines {lines_link(f)}"
            if f.get("location"):
                where += f", in <span class='loc'>{html.escape(f['location'])}</span>"
            out.append(f"<div class='finding'><h4>{esc(f.get('title'))}</h4><ul><li><b>File affected:</b> {where}</li>"
                       f"<li><b>Description:</b> {esc(f.get('description'))}</li><li><b>Question:</b> "
                       f"{esc(f.get('fix'))}</li></ul></div>")
    if report.get("not_checked"):
        attr, mark = target("not-checked")
        out.append(f"<h2 {attr}>Not checked{mark}</h2><ul>"
                   + "".join(f"<li>{esc(entry)}</li>" for entry in report["not_checked"]) + "</ul>")
    out.append(f"<p class='footer'>{COMPANY} | Dan Linter v{VERSION} | {html.escape(TAGLINE)}<br>Ideas or feedback? "
               f"{feature_request_link(report)}</p></body></html>")
    return "".join(out), counts, verdict


def browsers():
    candidates = []
    for env in ("PROGRAMFILES(X86)", "PROGRAMFILES", "LOCALAPPDATA"):
        base = os.environ.get(env)
        if base:
            candidates += [os.path.join(base, "Microsoft", "Edge", "Application", "msedge.exe"),
                           os.path.join(base, "Google", "Chrome", "Application", "chrome.exe")]
    candidates += ["/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
                   "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]
    for name in ("msedge", "microsoft-edge", "google-chrome", "google-chrome-stable", "chromium", "chromium-browser"):
        found = shutil.which(name)
        if found:
            candidates.append(found)
    candidates += glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium-*/chrome-linux/chrome"))
    return [c for c in candidates if os.path.exists(c)]


def find_pages(pdf_path):
    """Map each marked anchor to the page it landed on (0-based). Needs pypdf; returns None without it."""
    try:
        from pypdf import PdfReader
    except ImportError:
        return None
    pages = {}
    for index, page in enumerate(PdfReader(pdf_path).pages):
        # NFKC turns ligatures such as "ﬁ" (which fonts draw for "fi") back into plain letters, so anchors match
        text = unicodedata.normalize("NFKC", page.extract_text()).replace("\t", "").replace("\n", "").replace(" ", "")
        for anchor in re.findall(r"@@([\w-]+)@@", text):
            pages.setdefault(anchor, index)
    return pages


def relink(pdf_path, pages):
    """wkhtmltopdf turns links within the page into file:// links. Point them back at the right pages."""
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import ArrayObject, NameObject
    writer = PdfWriter(clone_from=PdfReader(pdf_path))
    for page in writer.pages:
        for annot in page.get("/Annots") or []:
            annot = annot.get_object()
            action = annot.get("/A")
            uri = str(action.get_object().get("/URI", "")) if action else ""
            anchor = uri.split("#", 1)[1] if uri.startswith("file://") and "#" in uri else None
            if anchor in pages:
                del annot[NameObject("/A")]
                annot[NameObject("/Dest")] = ArrayObject([writer.pages[pages[anchor]].indirect_reference,
                                                          NameObject("/Fit")])
    with open(pdf_path, "wb") as handle:
        writer.write(handle)


def stamp_footer(pdf_path):
    """Add the page footer to a wkhtmltopdf PDF (Edge and Chrome draw it from the CSS). Needs pypdf and reportlab."""
    try:
        from io import BytesIO
        from pypdf import PdfReader, PdfWriter
        from reportlab.pdfgen import canvas
    except ImportError:
        return
    writer = PdfWriter(clone_from=PdfReader(pdf_path))
    total = len(writer.pages)
    for number, page in enumerate(writer.pages, start=1):
        width, height = float(page.mediabox.width), float(page.mediabox.height)
        buffer = BytesIO()
        overlay = canvas.Canvas(buffer, pagesize=(width, height))
        overlay.setFont("Helvetica", 8)
        overlay.setFillColorRGB(0.5, 0.5, 0.5)
        overlay.drawRightString(width - 34, 22, f"Page {number} of {total}")
        overlay.save()
        page.merge_page(PdfReader(buffer).pages[0])
    with open(pdf_path, "wb") as handle:
        writer.write(handle)


def to_pdf(html_path, pdf_path):
    """Convert with the first converter that works. Returns its name, or None."""
    if os.path.exists(pdf_path):
        os.remove(pdf_path)
    url = "file:///" + os.path.abspath(html_path).replace(os.sep, "/").lstrip("/")
    for browser in browsers():
        command = [browser, "--headless=new", "--disable-gpu", "--no-sandbox", "--no-pdf-header-footer",
                   "--print-to-pdf-no-header", f"--print-to-pdf={os.path.abspath(pdf_path)}", url]
        try:
            subprocess.run(command, capture_output=True, timeout=120)
        except (OSError, subprocess.TimeoutExpired):
            continue
        if os.path.exists(pdf_path) and os.path.getsize(pdf_path) > 0:
            return os.path.basename(browser)
    wkhtml = shutil.which("wkhtmltopdf")
    if wkhtml:
        subprocess.run([wkhtml, "--quiet", "--enable-local-file-access", "--print-media-type", "--page-size", "A4",
                        "--margin-top", "14mm", "--margin-bottom", "16mm", "--margin-left", "12mm",
                        "--margin-right", "12mm", html_path, pdf_path], capture_output=True, timeout=180)
        if os.path.exists(pdf_path) and os.path.getsize(pdf_path) > 0:
            return "wkhtmltopdf"
    return None


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        return 1
    with open(sys.argv[1], encoding="utf-8") as handle:
        report = json.load(handle)
    for finding in report.get("findings", []):
        # Older findings files used "nit", which is now "pref"
        severity = str(finding.get("severity", "pref")).lower()
        finding["severity"] = "pref" if severity == "nit" else severity
    pdf_path = sys.argv[2]
    base = os.path.splitext(pdf_path)[0]
    html_path, print_path = base + ".html", base + ".print.html"
    content, counts, verdict = build_html(report)
    with open(html_path, "w", encoding="utf-8") as handle:
        handle.write(content)

    # First render with page placeholders, to find which page each section and file lands on
    with open(print_path, "w", encoding="utf-8") as handle:
        handle.write(build_html(report, markers=True, pages={})[0])
    converter, pages = to_pdf(print_path, pdf_path), None
    if converter:
        pages = find_pages(pdf_path)
        if pages:
            with open(print_path, "w", encoding="utf-8") as handle:
                handle.write(build_html(report, markers=True, pages=pages)[0])
            converter = to_pdf(print_path, pdf_path)
            if converter == "wkhtmltopdf":
                relink(pdf_path, pages)
    if converter == "wkhtmltopdf":
        stamp_footer(pdf_path)
    os.remove(print_path)

    if converter:
        print(f"PDF report written to {os.path.abspath(pdf_path)} (via {converter})")
        if pages is None:
            print("Contents page numbers left out: install pypdf (pip install pypdf) to add them.")
    else:
        print(f"No PDF converter found (Edge, Chrome or wkhtmltopdf), so the report is HTML only: "
              f"{os.path.abspath(html_path)}. Open it in a browser and use Print > Save as PDF.")
    print(f"HTML report: {os.path.abspath(html_path)}")
    print(f"Verdict: {verdict[1]} | " + ", ".join(f"{counts[level]} {LABELS[level]}" for level in LEVELS))
    return 0


if __name__ == "__main__":
    sys.exit(main())
