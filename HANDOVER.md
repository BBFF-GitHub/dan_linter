# Dan Linter: handover and maintainer's guide

*Dan Code is Neat Code, and Happy Dan means Happy Life!*

The Dan Linter is a Claude skill that reviews code the way Dan Bennett does in code reviews. It was built in November 2026 by working through real files and turning his review comments into rules. The rule and example code has since been made generic, with made-up names from a recipe and meal-planning app. This document is for whoever looks after it next. Claude does not need it to lint code; SKILL.md covers that.

**Owner:** Dan Bennett. Feature requests and feedback go to danbennett_227@outlook.com: the skill tells users this when they suggest a change, and every report has a "Raise new Feature Request for Linter" link that opens a drafted email.

**Picking this up in a new Claude chat:** upload `dan-linter.skill` (or the folder) and say: "Read HANDOVER.md, then let's carry on improving the Dan Linter." Then work the same way it was built: attach a real file, say what you would flag in review, and ask for the rule to be added.

---

## What is in the skill

| Path | What it is |
|---|---|
| `SKILL.md` | What Claude follows on every run: when to trigger, the two modes, the workflow, the report format, and the rule index |
| `references/general.md` | Rules for every file: GEN-01 to GEN-15, TEST-01 and TEST-02 |
| `references/csharp.md` | C# rules: CS-01 to CS-12 for all files, CTRL-01 to CTRL-05 for controllers, APP-01 for AppCode |
| `references/frontend.md` | Angular, TypeScript, React and Tailwind rules: FE-01 to FE-15 |
| `references/python.md` | Python rules: PY-01 to PY-11 |
| `references/css.md` | CSS and SCSS rules: CSS-01 to CSS-11 (CSS-05, inline styles, also applies to markup) |
| `references/security-performance.md` | Security and performance rules for every stack: SEC-01 to SEC-11, PERF-01 to PERF-10 |
| `references/docs.md` | Markdown rules: DOC-01 to DOC-06 |
| `references/pr-comments.md` | Dan's crib sheet: the exact PR comment wording for each rule |
| `scripts/check_lines.py` | Checks that must not be done by eye: line length, alignment padding, decorative comments, Python function spacing |
| `scripts/list_files.py` | Works out which files a repo audit covers, applying the skip list |
| `scripts/build_report.py` | Turns `findings.json` into the HTML and PDF report |
| `scripts/post_pr_comments.py` | Posts the Block, Warn and Suggest PR comments onto the matching lines of an Azure DevOps pull request (dry run unless `--post`) |
| `scripts/ensure_gitignore.py` | Adds `.dan-linter/` to a repo's `.gitignore` so reports are never committed |
| `examples/` | Files that pass every rule: a model, a controller with its AppCode companion, an AppCode class and a Python script |
| `assets/` | The four "Does Dan approve?" photos, already given their red, amber, pink and green borders, and the Bennett Technology B mark and corner stripes used in the report header |

99 rules in total: 15 GEN, 2 TEST, 15 FE, 12 CS, 5 CTRL, 1 APP, 11 PY, 11 CSS, 11 SEC, 10 PERF and 6 DOC.

---

## How a run works

1. **Trigger:** "run the Dan Linter", "Dan, check this", "would Dan approve this", or a request to lint or review code. "Dan, audit this repo" starts a repo audit.
2. **Two questions first:** include the unit test checks? Review the docs?
3. **Commit review** (default): the staged changes, or attached files. **Repo audit:** a whole repo or folder, folder by folder.
4. Claude reads the matching rule files, runs `check_lines.py`, and applies the rules.
5. Findings go into `findings.json`, then `build_report.py` makes the HTML and PDF. In Claude Code they are saved in `<repo>/.dan-linter/`.
6. The chat shows the verdict and findings, and ends by offering to fix them.

Each finding has: Lines affected, Description, PR comment to add, and Fix.

**Severity** (Dan's own definitions, from November 2026):

| Severity | Colour | Meaning |
|---|---|---|
| Block | red `#C00000` | Code is at risk of breaking or compromising the product. ABSOLUTELY MUST change |
| Warn | amber `#ED7D31` | Code is not cost-effective, is messy, or doesn't follow best developer practice. MUST change |
| Suggest | pink `#EA97FB` | Understandable why it was written that way, but not recommended. SHOULD change |
| Pref | grey `#A6A6A6` | Dan's personal preference. COULD change |

The verdict, and Dan's photo, follow the most serious finding: red (any Block, "NO"), amber (any Warn, "PARTIALLY"), pink (any Suggest, "MOSTLY"), or green (only Prefs or nothing, "YES").

---

## Maintaining the rules

### Add a rule

1. **Pick the file** by what the rule covers: `general.md` for every language, otherwise the stack's own file. In `csharp.md`, put it under "All C# files", "Controllers" or "AppCode / Utilities".
2. **Give it the next ID** in that group (e.g. GEN-16, FE-16). Never reuse or renumber an ID: old reports and PR comments refer to them.
3. **Write it in the same shape as the others:** a `## ID Title (Severity)` heading, what to flag, a Bad and a Good example (ideally based on real code, with the names made generic). End it with a `**Why it matters:**` line (what goes wrong without the rule, in one or two plain sentences) and an `**Industry standard:**` line naming the standard it lines up with, checked against its source, or "Team convention." if it is house style. The report reads the "Why it matters" line straight from the rule file.
4. **Add it to the Contents list** at the top of that file, if it has one.
5. **Add a row to the rule index** at the bottom of `SKILL.md`. `build_report.py` reads rule names from this table, so the report shows the new rule's name automatically.
6. **Add its PR comment** to the crib sheet in `pr-comments.md` if there is set wording. Otherwise Claude writes one in the same voice.
7. **Check the examples still pass.** If the new rule would flag something in `examples/`, fix the example, because the examples are meant to pass everything.
8. **Repackage and test** (see below).

If a rule can be checked mechanically (counting, matching a pattern), add it to `check_lines.py` rather than relying on Claude to spot it. Line lengths in particular must never be counted by eye.

### Change a rule's severity

Update it in three places: the rule's heading, the Contents list at the top of its file, and the rule index in `SKILL.md`.

### Change what gets skipped

The skip list is in two places that must match: "Files to skip" in `SKILL.md`, and `IGNORED_DIR_NAMES`, `IGNORED_DIR_PATTERNS` and `IGNORED_FILE_PATTERNS` at the top of `scripts/list_files.py`.

### Change the report

Everything about the report's look is in `scripts/build_report.py`: the CSS near the top, then the parts in order (contents, summary by file, summary by rule, rules per file, findings by file). The Bennett Technology brand colours and fonts, and the severity colours, are constants at the top. Change the layout there, not in `SKILL.md`. The format of `findings.json` is described in the script's opening comment.

### Change a photo

Replace the file in `assets/` with a square PNG of the same name: `unhappy_dan.png` (Block), `warn_dan.png` (Warn), `suggest_dan.png` (Suggest) or `happy_dan.png` (Pref or nothing). The current ones were cropped to a circle and given a 4% border in the verdict colour (red `#C00000`, amber `#ED7D31`, pink `#EA97FB`, green `#00B050`). Ask Claude to do the same for a new photo.

### Repackage and test

1. Run the checks over the examples and scripts, which should come back clean:
   `python scripts/check_lines.py examples/*.cs examples/*/*.cs examples/python/*.py scripts/*.py`
2. Build a test report from any `findings.json` (e.g. from a real run in `.dan-linter/`):
   `python scripts/build_report.py findings.json test.pdf`
3. Package it: in claude.ai, ask Claude to repackage the skill with skill-creator. Otherwise, zip the `dan-linter` folder, with the folder itself at the top of the zip, and rename it to `.skill` (or upload the `.zip` as it is).
4. Bump the version: in `SKILL.md` (the line under the tagline) and `VERSION` near the top of `scripts/build_report.py`, so reports and feature requests say which version they came from.
5. Upload it in Customize > Skills, replacing the old version, and run it on a file you know well.

### House style for the skill itself

No em-dashes anywhere: rules, reports, PR comments or code comments. The skill's own code follows its own rules, including 120-character lines and no alignment padding.

---

## Decisions log

The reasons behind the choices most likely to be questioned.

- **"Code is real estate" (CS-02, FE-02, PY-11).** SonarCloud is licensed per line of code analysed, so every line saved is money saved. Blank lines and comments are not billed, which is why GEN-13 (blank lines between stages of a method) does not conflict with it.
- **120 characters, not counting indentation.** Indentation depth should not count against you. 130 is allowed for a single item that cannot be split, such as a URL or message.
- **Markup gets 140 / 150.** JSX and HTML lines were flagged far too often at 120.
- **Never split:** SVG data, long `className` lists, long user-facing text and AI prompts, because splitting them is risky or harder to read. Type definitions, config files and top-level constant data are exempt from FE-02 altogether.
- **Braces stay in C#.** Standard C# style keeps `{` on its own line; condensing applies to everything else.
- **Object initialisers stay one property per line,** inside methods, including anonymous objects (v1.3). They read better as a list, and `dotnet format` lays anonymous types out that way.
- **The pipeline wins (v1.3).** Where a repo's pipeline runs `dotnet format --verify-no-changes` or an OpenAPI check, the linter checks for it first and never recommends a fix that would fail it. CS-01 keeps its labels but follows the formatter's alphabetical order, with a global using for an external namespace that would sort after an internal one. Raised as a feature request by a client's developers, December 2026.
- **Braces:** a single statement needs no braces, but more than one statement on one line keeps them (removing them would leave only the first statement conditional), and so does a single multi-line block of JSX. In C# and TypeScript (CS-04, FE-14), a loop whose body is an `if` keeps its braces even when the `if` is the only statement (December 2026, after the linter told a developer to strip them), so it is always clear where the loop ends.
- **`var` is fine for streams, groupings, long async results, `out var` and config sections,** and is otherwise a Warn.
- **`///` comments replace `[Description]` attributes,** including `[property: Description]` in records, **except where `[Description]` feeds the API docs** (v1.3): `Microsoft.AspNetCore.OpenApi` on .NET 9 reads `[Description]`, not XML comments, so removing it broke a client's OpenAPI check. XML comments feed it from .NET 10. Comments only on public methods; private ones just need `//` where the logic is not obvious.
- **"Components", not "Modules",** in C# and frontend import labels. Python keeps "Modules", which is the Python term.
- **Several Python imports on one line are fine (v1.3.2).** PY-02 does not ask for one module per line, although PEP 8 prefers it; the group and its order still apply.
- **Python naming:** camelCase or snake_case are both fine, as long as a file uses one.
- **Unit test and docs checks are optional per run,** because some repos have no tests yet by design, and the checks would fill the report with Blocks.
- **PDF via Edge.** The first version needed reportlab, which developer machines did not have. Edge comes with Windows; Chrome and wkhtmltopdf are fallbacks, and the HTML is always kept.
- **Contents page numbers need pypdf;** the report is rendered twice to find them. The footer page numbers do not need it.
- **Tailwind stays on 3.4 while the shared UI library needs it.** GEN-10 is a Suggest, except for an outdated Tailwind version in a project using the team's Tailwind UI library, which is a Pref, because `@company/ui` is built for Tailwind 3.4. Once the library supports a newer version, remove the exception from GEN-10.
- **Names from another tool's data are left alone (v1.2.3).** GEN-06 does not flag, or suggest renaming, names that mirror JSON keys, API fields or file formats owned by another tool, because renaming them risks breaking the import or export. Raised after the linter flagged the DanOS import models in BBFF_F1_Tracker.
- **Every rule says why (v1.2).** Developers asked why rules matter, so each rule ends with "Why it matters" and "Industry standard" lines, and the report shows the why under each rule's heading. House-style rules are labelled "Team convention" rather than given a borrowed standard. The security rules cite the OWASP Top 10:2025. The same text is in the Dan Linter rules guide doc for sharing with developers.
- **Fixes are checked, not trusted.** Developers found that fixing findings in the same session often introduced new ones, because the agent fixed from the report rather than the rules. "Fixing findings" in `SKILL.md` now makes Claude re-read the rule files before each batch, follow a list of the rules fixes most often break, and run a Dan Linter pass over its own changes afterwards, fixing anything new (two rounds at most).
- **PR comments are posted by script, with a confirmation.** `post_pr_comments.py` posts Block, Warn and Suggest comments (not Prefs, to keep pull requests readable), tagged with their tier, e.g. `[WARN]` (no rule IDs). It signs in with a personal access token in `AZURE_DEVOPS_PAT`, because the developers do not have the Azure CLI. It is a dry run unless `--post` is given, Claude always asks before posting, and it refuses to post if the local code is not the pull request's latest commit, so comments never land on the wrong lines. It was tested against a stand-in for the Azure DevOps API, not a live organisation, so check the first real run closely.
- **CSS order must not matter.** CSS-03 sorts entries alphabetically, but sorting can change how a page looks when two entries override each other. Dan's rule is that styling should be written so the order does not matter, so an order dependency is flagged and fixed first, then the entries sorted. File layout: imports, main entries, `@media` blocks, then `::ng-deep`.
- **One colour palette, shared everywhere (CSS-07).** Every hardcoded colour is flagged, not just repeated ones, and `check_lines.py` lists them all so none are missed. Tailwind arbitrary colours (`bg-[#1A1A2E]`) count as hardcoded. The palette file feeds the Tailwind config, stylesheets read it through Tailwind's `theme()` function (a CSS file cannot import JavaScript), and fixes must name colours that really exist. `will-change` inline styles are not flagged by CSS-05. An inline style whose colour is a shared palette constant (`style={{ color: BRAND_RED }}`) is a Suggest, not a Warn, because the colour is already shared; literal values stay a Warn.
- **No rule IDs in PR comments.** Comments are tagged with their tier only, e.g. `[WARN]`.
- **Security and performance (v1.1).** If AI can review code for performance and security, it should, so the Dan Linter does too. SEC-02 (explicit `[Authorize]` / `[AllowAnonymous]`) is only a Suggest, because the team has not used `[AllowAnonymous]`; the serious part, checking a user may see the record they ask for, is its own Block (SEC-11). Every report shows a PEN Test Readiness indication, worked out from the security findings alone; it is deliberately worded as an indication, not a pass or fail.
- **Reports use the Bennett Technology brand (December 2026).** Montserrat headings, Segoe UI body text (Arial as the fallback), ink #050505 text, green #00A352 rules under headings, black table headers, the B mark with "Bennett Technology" beside it and the corner stripes on the first page, and "Bennett Technology | Dan Linter" in the footer. Green and orange are only used for rules and shapes, and small orange text uses #C93510, because both fail contrast at body size on white. The severity colours (red, amber, pink, grey) are Dan's own and were kept, as were the photo borders that match them.
- **Reports go in `.dan-linter/`,** and `ensure_gitignore.py` keeps them out of commits.
- **Four tiers, not three.** The original Block / Warn / Nit scale was replaced after feedback from the developers using it: Nit became Pref, Suggest was added between Warn and Pref, and 29 rules were re-graded (e.g. GEN-02, GEN-07, CS-06, CS-08 and PY-05 up to Block). Older `findings.json` files that say "nit" are read as "pref".

---

## Parked ideas

- **Posting PR comments from a pipeline,** so the linter's comments appear on every pull request without anyone running it. Needs Claude to run in the build pipeline, with a token held as a pipeline secret.
- **GitHub pull requests,** alongside Azure DevOps. `post_pr_comments.py` would need a second set of API calls.
- **Explicit types in TypeScript,** like CS-12 for C#. Deferred until it comes up in review.
- **A pre-commit hook** that runs `check_lines.py` on every commit, as a lightweight safety net between full reviews.
- **A Claude Code hook** that runs `check_lines.py` after every file edit and feeds the result straight back to the agent, so mechanical rule breaks are corrected as they are written.
- **A `CLAUDE.md` in each repo** with the Block and Warn rules on one page, so any agent writing code there follows the standards even when the skill is not running.
- **SQL rules.** Out of scope so far; there were no SQL files to review.
- **CSS line length.** CSS files are not length-checked; no CSS line length rule has been set.
