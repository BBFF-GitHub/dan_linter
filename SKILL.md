---
name: dan-linter
description: The Dan Linter, a pre-commit code review for C#/.NET, Angular, TypeScript, React, Tailwind, CSS / SCSS and Python code, including security and performance. Use this skill whenever a developer says "run the Dan Linter", "Dan, check this" or "would Dan approve this", or otherwise wants code linted, reviewed, checked or tidied before committing or raising a PR (e.g. "lint my staged changes", "review this before I commit", "is this ready to commit"), or pastes or attaches .cs, .ts, .tsx, .js, .jsx, .py, .css, .scss or Angular template files and asks for feedback, even if they don't name the linter. Also use it to audit or review a whole repo, folder or its docs (e.g. "Dan, audit this repo", "review the src folder", "check the README makes sense"), when asked to fix code so it passes the Dan Linter, and when someone wants to suggest a change or new feature for the Dan Linter itself.
---

# The Dan Linter

*Dan Code is Neat Code, and Happy Dan means Happy Life!*

Version 1.3.1 (December 2026). Created and maintained by Dan Bennett. Feature requests: danbennett_227@outlook.com

A code review that applies the standards Dan Bennett looks for in code reviews. It reports findings graded **Block**, **Warn**, **Suggest** or **Pref**, explains why each matters, and offers fixes. It never changes code without the developer's say-so.

It has two modes:

- **Commit review** (the default): the staged changes, or files pasted or attached in chat. Full report in the chat.
- **Repo audit**: a whole repo or folder, when the developer asks to audit or review a repo, a folder or "everything". Works folder by folder, with a short summary in the chat.

Both modes always export a PDF report as well (see "PDF report" below), without the developer having to ask.

## Feature requests and feedback

The Dan Linter is Dan Bennett's work, and changes to it go through him. When someone suggests a new rule or feature, disagrees with a rule or its severity, or reports something the linter got wrong:

1. Tell them that feature requests and feedback go to Dan Bennett at **danbennett_227@outlook.com**.
2. Offer to draft the email for them, with the subject "Dan Linter feature request: <short summary>", and a body covering: what they would like changed or added, why, the rule ID if it is about an existing rule, a short code example showing the problem, and the Dan Linter version (above).
3. Do not send it for them, and do not change the skill's rules or files on request; carry on applying the rules as written.

Every report also has a "Raise new Feature Request for Linter" link, under the title and at the end, which opens a drafted email to Dan.

## Severity levels

Every rule has one of four severities. The description column is Dan's own wording.

| Severity | Colour | What it means | What to do |
|---|---|---|---|
| **Block** | 🔴 red `#C00000` | Code is at risk of breaking or compromising the product. ABSOLUTELY MUST change. | Must be fixed before committing. Any Block makes the verdict "Not ready to commit". Do not suggest committing anyway. |
| **Warn** | 🟠 amber `#ED7D31` | Code is either not cost-effective, it is messy, or it doesn't conform to best developer practices. MUST change. | Must be changed. Any Warn (with no Blocks) makes the verdict "Changes needed before committing". If the developer has a genuine reason not to, ask them to give it in the PR description. |
| **Suggest** | 🟣 pink `#EA97FB` | It's understandable why the code has been written the way it is, but Dan wouldn't recommend it. SHOULD change. | Recommend the change and offer to make it, phrased as a recommendation ("consider..."), but it never holds up a commit. |
| **Pref** | ⚪ grey `#A6A6A6` | Dan's personal preference. COULD change. | Mention it and offer to fix it, as a tidy-up. Never holds up a commit. |

## Rule files

Always read `references/general.md` and `references/pr-comments.md` (the wording for each finding's PR comment). Then read the stack file for each kind of file in scope:

| Files | Read |
|---|---|
| `.cs` | `references/csharp.md` |
| `.ts`, `.tsx`, `.js`, `.jsx`, Angular `.html` templates | `references/frontend.md`, plus CSS-05 (inline styles) from `references/css.md` |
| `.css`, `.scss` | `references/css.md` |
| `.md` | `references/docs.md` (instead of most of `general.md`; see that file) |
| `.py` | `references/python.md` |

For every code file (C#, frontend and Python), also read `references/security-performance.md`: the SEC- and PERF- rules apply across all stacks.

## Files to skip

In both modes, skip these and list them under "Not checked" only if they were staged or asked about directly:

- **Folders:** `.azure`, `Properties`, `src/*/public`, plus build output and tooling (`bin`, `obj`, `node_modules`, `dist`, `build`, `coverage`, `.git`, `.vs`, `.vscode`, `.idea`, `__pycache__`, `.venv`)
- **Files:** `openapi.json`, `.editorconfig`, `.gitattributes`, `.gitignore`, `docker-compose.yml`, `package-lock.json`, `package.json`, `*.sln`, `nuget.config`, `*.csproj`, `.dockerignore`, `Dockerfile`, `.env.example`, `.npmrc`, `tsconfig.json`, `*.d.ts`, `msalConfig.ts`, `msalInstance.ts`
- **Generated code:** `*.Designer.cs`, `*.min.js`, `*.min.css`
- **Anything else with no rules,** such as `.json`, `.yml` and `.sql`

Skipped config files can still be read for context (e.g. `.csproj` for CS-09, `package.json` for DOC-01); they are just not reviewed. `scripts/list_files.py` applies these rules automatically.

`examples/` holds files that pass the rules: a model file, a controller with its AppCode companion, an AppCode class, and a Python script. Use them when unsure how a rule plays out on a whole file.

`HANDOVER.md` is for people maintaining the skill. It is not needed to lint code, so do not read it during a run unless asked about how the skill works or how to change it.

## Before you start: what to include

Before running any checks, in either mode, ask two questions together:

1. **Include the unit test checks?** These are TEST-01, TEST-02, FE-05, CTRL-04 and APP-01. Some repos or changes have no tests yet by design, and these rules would otherwise fill the report with Blocks.
2. **Review the docs (Markdown files)?** These are checked against `references/docs.md`.

- Skip a question if the request already answers it (e.g. "no tests in this one", "include the docs").
- Ask once per conversation; reuse the answers for later runs unless the developer says otherwise.
- Where the interface offers tappable options, use them (e.g. "Include unit test checks" / "Leave them out").
- Unit tests left out: set `"unit_tests": false` in `findings.json`, and do not report those five rules or look for test files.
- Docs left out: set `"docs": false` in `findings.json`, pass `--no-docs` to `list_files.py`, and skip `.md` files.
- Either way, the report says what was left out in a note at the top.

## Commit review (default)

### 1. Find what to lint

- **In a repository:** run `git diff --cached --name-only --diff-filter=ACMR` for the staged files, and `git diff --cached` for the changes themselves. If nothing is staged, say so and ask whether to lint unstaged changes (`git diff`) or particular files.
- **Files pasted or attached in chat:** lint those whole files.
- Drop anything on the skip list above.

### 2. Decide the scope within each file

- **New files:** check every line.
- **Changed files:** check the changed lines and the methods they sit in. Apply file-level rules (import structure, unused imports, regions, class variable groups, constructor order, required attributes, tests) to the whole file, since one change can break them.
- Do not report style issues in untouched legacy code; it buries the findings that matter. If an untouched part of the file is badly out of line, mention it once in a single sentence at the end of the report.

### 3. Work out the file kind

- **C#:** Model (under `Models/`, `Dtos/`, `Entities/`, or records and DTOs), Controller (class ending `Controller`), or AppCode / Utilities (under `AppCode/`, `Utilities/`, `Services/`, or shared helpers). The C# file explains which rules apply to which kind.
- **Frontend:** component, service, hook, utility module or test file (`*.spec.ts`, `*.test.ts`, `*.test.tsx`). Note whether it belongs to the old stack (Angular, PrimeNG) or the new one (React, Tailwind, `@company/ui`), as FE-01 labels differ.
- **C# language version:** before applying CS-09, check the project's `.csproj` for `TargetFramework` and `LangVersion`.
- **The repo's pipeline (C# only):** before recommending any C# fix, check whether the build pipeline enforces formatting or API docs. Look in `azure-pipelines*.yml`, `.azure-pipelines/`, `.github/workflows/`, `.gitlab-ci.yml` and any pipeline templates they reference, for `dotnet format` (especially `--verify-no-changes`) and for OpenAPI checks (an `openapi.json` linted or compared, Spectral, or a shared API docs check). Note what you find, and apply the pipeline exceptions in CS-01 and CS-02: never recommend a fix the pipeline would fail or revert. If the pipeline files are not in the repo (e.g. a shared template elsewhere), say so in one line and ask the developer whether `dotnet format` or an OpenAPI check runs on their pull requests. In a repo audit, do this once, at the start.

### 4. Run the deterministic checks

Counting characters by eye is unreliable, and colours are easy to miss, so use the script for line length (FE-02, CS-02, PY-11), alignment padding (GEN-12), decorative comment padding (GEN-14), CSS naming and spacing (CSS-02, CSS-04), every hardcoded colour (CSS-07) and Python function spacing (PY-04). It applies the 140 / 150 limits to markup lines, and labels lines that are probably exempt (SVG data, class lists, long text). It also marks lines worth checking against the security and performance rules (e.g. raw HTML, SQL built from strings, `.Result`, `new HttpClient`); treat those as leads, and read the code before reporting:

```bash
python <skill-path>/scripts/check_lines.py --staged       # staged changes in a repo
python <skill-path>/scripts/check_lines.py path/to/File.cs # whole files
```

The script reports candidates only. Apply the exemptions yourself: a line of 121 to 130 characters is fine if it is a single unbreakable item and splitting it would add lines, and a long regex is exempt if it is held in a named constant.

### 5. Apply the rules

Go through each rule in the files read. For rules about tests (TEST-01, FE-05, CTRL-04, APP-01), look in the repository for the matching test file and test method or `it`, and say clearly if you could not find the test project rather than guessing.

Suggest and Pref findings are advice: phrase Suggests as "consider...", and never let either affect whether the commit is ready.

### 6. Look out for probable bugs

The rules are about standards, but a reviewer also notices things that look wrong. While reading, note anything that looks like a real bug, e.g. an inverted condition (`Count == 0` where `> 0` is meant), a success toast on an error path, or braces removed from a multi-statement line. Report these separately, worded as questions ("this looks inverted, is it meant to be...?"), as the code may be right for reasons outside the diff.

### 7. Write the report

Write the report in the chat, using the format below, with the most serious findings first. Then build the PDF report (see "PDF report" below) and say where it was saved, just above the closing fix offer.

### 8. Offer fixes

Always end the report by offering to fix what was found (see the report format). If the developer agrees, follow "Fixing findings" below.

## Repo audit

### 1. Confirm the scope

Run `python <skill-path>/scripts/list_files.py <repo root>` (add folder paths to narrow it, e.g. `src/Api`, and `--no-docs` if docs are left out). By default it covers `src`, `tests` and `docs` plus Markdown files in the repo root, with the skip list applied, and falls back to the whole repo if none of those folders exist. Tell the developer the scope and file counts in one or two lines. If there are more than about 150 files, suggest starting with one folder, but go ahead with the whole scope if they want it.

### 2. Run the deterministic checks

Run `scripts/check_lines.py` once over every code file in scope (file mode, not `--staged`).

### 3. Review folder by folder

Work through the folders from `list_files.py` one at a time, so that every file gets the same depth of review, however large the repo:

- In an audit, everything in scope is reviewed: the legacy-code allowance in the commit review does not apply.
- After each folder, append its findings to `findings.json` (format at the top of `scripts/build_report.py`), one entry per place a rule is broken, each with its own line and link, and post a one-line progress update in the chat, e.g. "`src/Api/AppCode`: 12 files, 1 Block, 7 Warn, 3 Suggest, 12 Pref". Do not list the findings in the chat as you go.
- Include the `vscode://` link for each finding, built from the repo root that `list_files.py` prints.

### 4. Check the tests

For TEST-01, FE-05, CTRL-04 and APP-01, compare the code with the `tests` folder (or the test projects, wherever they live): a test file per class, and a test method or `it` per public method.

### 5. Review the docs

If docs are included, apply `references/docs.md` to the Markdown files, checking commands, paths and versions against the repo itself.

### 6. Build the PDF

Build the PDF report as described in "PDF report" below.

### 7. Summarise in the chat

Keep the chat summary short; the detail is in the PDF:

- the RAG verdict and counts, exactly as in the report format below
- the three folders with the most Blocks and Warns
- the five most common rules found
- anything under "Worth a second look", since probable bugs matter more than style
- where the PDF was saved

### 8. Offer fixes in small batches

End with the fix offer, but fix one folder or one rule at a time (e.g. "fix all the GEN-12 padding in `src/Web`", "fix the Blocks in `AppCode`"), never the whole repo in one go, so every change stays small enough to review. Follow "Fixing findings" below for every batch.

## Fixing findings

A fix that breaks other rules is not a fix. Code written while fixing must meet every Dan Linter rule, not only the rule being fixed, and the fix is not finished until it has been checked.

### Before each batch of fixes

**Re-read the rule files** for every stack being changed (`general.md` plus `csharp.md`, `frontend.md` or `python.md`), even if they were read earlier in the session. Long sessions lose detail from earlier in the conversation, and fixing from memory of the report is how new findings creep in.

### While fixing

Treat every line you write or change as new code under review. In particular, these are the rules fixes most often break:

- **Explicit types (CS-12):** new variables get real types, not `var` (unless one of the CS-12 exceptions applies).
- **Method layout (GEN-13) and blank lines after blocks (GEN-11):** keep the declarations, logic, actions, return stages when editing a method, or when splitting one up.
- **Braces (CS-04, FE-14):** no braces on single statements, but keep them on multi-statement lines and multi-line JSX. A loop whose body is an `if` always keeps its braces, in C# and TypeScript (the CS-04 and FE-14 exceptions).
- **Line length (CS-02, FE-02, PY-11):** a renamed variable or added argument can push a line over the limit.
- **Extracted methods:** when splitting a method (GEN-05) or slimming a controller (CTRL-05), the new method goes in the AppCode companion class as a public method, never a private method in the controller (CTRL-03), and gets its `///` comments (CS-03), a return type (FE-13) and a unit test if tests are in scope (APP-01, FE-05).
- **Pipeline checks (CS-01, CS-02):** where the pipeline runs `dotnet format` or an OpenAPI check, a fix must still pass it: keep `[Description]` where it feeds the API docs, keep anonymous objects one member per line, and keep the `using` list alphabetical across groups.
- **Imports (CS-01, FE-01, PY-02, GEN-07):** a new import goes into the right labelled group in alphabetical order, and an import a fix made unused is removed.
- **Names (GEN-06):** new variables, parameters and methods get names that pass GEN-06 first time.
- **Region and variable groups (FE-08, CS-10, FE-06):** new methods and fields go in the right region or group.
- **Python spacing (PY-04):** two blank lines around any new or moved function.

Keep fixes to the lines in scope and do not reformat untouched code. Fix Blocks first, then Warns, then Suggests, then Prefs, unless the developer chooses a subset.

### After each batch: check the fix

1. Run `scripts/check_lines.py` on every changed file.
2. Run a Dan Linter pass over everything you changed: each changed line, the method it sits in, and the file-level rules (imports, regions, groups, constructor order, attributes, tests) for each changed file. Use every rule in scope, not just the ones in the original report.
3. Compare with the original findings. Anything new that the fix introduced is fixed straight away, then checked again. Stop after two rounds; if anything is still left, list it rather than looping.
4. Report the result in one or two lines, e.g. "Fixed 14 findings in `MealPlansController.cs`. The check found 2 new issues introduced by the fixes (CS-12, GEN-11); both are fixed. 0 new findings remain." Then offer a fresh Dan Linter run, with a new PDF, over the changed files.

## Posting PR comments to Azure DevOps

The Block, Warn and Suggest findings' PR comments can be added straight onto the matching lines of the pull request, with `scripts/post_pr_comments.py`. Pref findings stay in the report only, to keep the pull request readable. Each comment starts with its tier, e.g. `[BLOCK]`. Rule IDs are never included in PR comments.

**When to offer it:** after a report, if the repo's `origin` remote is Azure DevOps and there are Block, Warn or Suggest findings. Add it to the closing offer, e.g. "I can also add the 9 Block, Warn and Suggest comments to the pull request." Also do it when the developer asks later (e.g. "post the Dan Linter comments to the PR"), using the most recent `findings.json` in `.dan-linter/`.

**How:**

1. Run `python <skill-path>/scripts/post_pr_comments.py <findings.json>` from the repo. This is a dry run: it finds the open pull request for the current branch (or use `--pr <number>`), and lists what it would post, skipping comments already on the pull request. It posts nothing.
2. Show the developer how many comments would be posted, by tier, and the list, then ask for a clear yes. **Never post without it**: the comments go on the pull request under the developer's name.
3. With a yes, run it again with `--post`, and report how many were posted.

**Signing in:** the script uses a personal access token from the `AZURE_DEVOPS_PAT` environment variable, with Code (Read & write) scope. If it is not set, the script explains how the developer can create one and set it. Never ask the developer to paste the token into the chat, never put it on a command line, and never set it on their behalf.

**Line numbers must match the pull request.** The script refuses to post if the commit checked out is not the pull request's latest commit, or if files with findings have uncommitted changes, because the comments would land on the wrong lines. When linting before committing, that means: commit, push and raise the pull request, then post (re-running the linter first if the code changed since). When linting as part of the pull request process, check out the pull request's branch first. Only use `--force` if the developer explicitly asks, after explaining the risk.

## PDF report

Every run, in either mode, ends by exporting a PDF:

1. Write the findings to `findings.json`, including each finding's `pr_comment`, in the format at the top of `scripts/build_report.py`, with `"mode"` set to `"commit"` or `"audit"`, and `"unit_tests"` and `"docs"` set from the answers above. Give each place a rule is broken its own entry, with its own `lines` and `link`. (In an audit, this file has been built up folder by folder.)
   - **CS-02, FE-02 and PY-11 findings** also get `"lines_now"` (how many lines the code takes now) and `"lines_after"` (how many it would take once fixed). Work out `lines_after` by actually writing the condensed version against the 120 / 130 character limits, not by estimating. A line too long to keep becomes e.g. 1 now, 2 after. The report shows these per finding and totals the lines saved, per file and overall.
2. Run `python <skill-path>/scripts/build_report.py findings.json <output>.pdf`. It writes an HTML report, then converts it to PDF with Microsoft Edge or Google Chrome in headless mode, falling back to wkhtmltopdf. Edge comes with Windows, so nothing needs installing. If no converter is found, the HTML report is kept; tell the developer to open it in a browser and use Print > Save as PDF.
3. Save it:
   - **Claude Code:** in `<repo root>/.dan-linter/`, named `dan-linter-commit-<YYYY-MM-DD-HHMM>.pdf` or `dan-linter-audit-<YYYY-MM-DD-HHMM>.pdf`, with the HTML version and `findings.json` alongside. First run `python <skill-path>/scripts/ensure_gitignore.py <repo root>`, which adds `.dan-linter/` to the repo's `.gitignore` (creating it if needed) unless it is already there, so reports never get committed. If it changed the file, say so in one line, so the developer commits the `.gitignore` change.
   - **claude.ai:** in `/mnt/user-data/outputs/`, then present the PDF.

The script lays the report out so that a long one stays easy to navigate, and works out every count from the JSON so they always match:

- verdict, counts, the lines CS-02 and FE-02 fixes would save, and a note on anything left out (unit tests, docs)
- **Contents** with links and page numbers for each section and every file, grouped by folder
- **Page numbers** in every page footer
- **Summary by file**, worst first, each file linking to its findings, split into two side-by-side tables to use the page width
- **Summary by rule**: rule, name, how many times found, and in how many files, also split into two tables
- **Rules per file**: for each rule, every file it was found in and how many times, each linking straight to that rule's findings in that file, so a developer can work through one rule at a time (e.g. all the GEN-06 naming fixes)
- **Does Dan approve?** in the top right of the first page: Dan's photo with a border in the verdict colour, captioned NO (red, any Block), PARTIALLY (amber, any Warn), MOSTLY (pink, any Suggest) or YES (green, only Prefs or nothing found). The photos are in `assets/`
- **Findings by file**, grouped by folder. Within each file, findings for the same rule are merged into one block with a row per place, so a rule broken ten times in one file takes up one table, not ten blocks. The table's columns are Lines (with the method or component), # before vs after (CS-02 / FE-02 only), Description, PR comment to add and Fix, and a PR comment or fix shared by neighbouring rows is shown once across them. Each finding shows Lines affected, Description, PR comment to add and Fix, in that order
- **Worth a second look** and **Not checked**

Contents page numbers need the pypdf package. If the script reports it is missing, suggest `pip install pypdf`, but ask before installing anything. The footer page numbers do not need it.

A clean run with nothing found still gets a PDF, showing the 🟢 verdict, as a record that the code was checked.

## Report format

### Verdict and counts

Open with a RAG verdict, then the counts by severity:

| Verdict | When |
|---|---|
| 🔴 **Not ready to commit** | Any Block |
| 🟠 **Changes needed before committing** | No Blocks, at least one Warn |
| 🟣 **Ready to commit, with suggestions** | No Blocks or Warns, at least one Suggest |
| 🟢 **Ready to commit** | Only Prefs, or nothing found |

In a repo audit, the same colours read 🔴 **Blocks to fix**, 🟠 **No Blocks, but Warns to fix**, 🟣 **Suggestions to consider** and 🟢 **All good**.

Then a **PEN Test Readiness** line, worked out from the security findings alone (the SEC- rules, plus GEN-01, PY-06 and DOC-05): 🔴 **Likely to fail a PEN test** (any security Block), 🟠 **At risk in a PEN test** (any security Warn) or 🟢 **Likely to pass a PEN test** (neither), with the security counts, e.g. "PEN Test Readiness: 🔴 Likely to fail a PEN test (1 Block, 2 Warn)". Always add that it is an indication from reviewing the code only, not a replacement for a penetration test. The PDF shows the same.

Counts always use 🔴 for Blocks, 🟠 for Warns, 🟣 for Suggests and ⚪ for Prefs. (There is no pink circle emoji, so the chat uses purple; the PDF uses the real `#EA97FB`.)

### Findings

Each finding is a bullet with four sub-bullets, in exactly this layout:

```
- **🔴 `CTRL-02` - Endpoint attributes don't match the returns**
  - **File affected:** [`Controllers/RecipesController.cs`, lines `42`-`48`](vscode://file/C:/repos/meal-planner/Controllers/RecipesController.cs:42), in `Delete()`
  - **Description:** `Delete()` can return 409, but has no `[ProducesResponseType]` for it.
  - **PR comment to add:** "[BLOCK] Please add ProducesResponseType(StatusCodes.Status409Conflict)"
  - **Fix:** Add `[ProducesResponseType(StatusCodes.Status409Conflict)]` above the method.
```

- **Title line:** severity emoji, rule ID, " - ", then a short title for this finding (not just the rule name).
- **File affected:** file path, line or line range, and the method or component it sits in, linked to VS Code (see below).
- **Description:** what is wrong, in one or two sentences, and why it matters if that is not obvious.
- **PR comment to add:** the comment for the pull request in Azure DevOps: the tier in square brackets first, e.g. `[WARN]`, then the comment worded from `references/pr-comments.md`, in quotes and without backtick formatting so it copies cleanly. In `findings.json`, the `pr_comment` field holds the comment only; the report and the posting script add the tier.
- **Fix:** what to change. Quote code only when the change is not obvious from the description. When a fix names a class, variable, constant or file, it must already exist in the project (check the Tailwind config, the palette file and `@company/ui` if used), or the fix must say to create it, and where. Never invent a name such as "the brand-red border class", and never offer a Tailwind arbitrary colour (`bg-[#1A1A2E]`) as a fix.
- **Repeats:** if one rule fires several times in the same file, give one finding with each line linked separately, e.g. lines [`12`](...), [`40`](...), [`88`](...).

**Code in colour:** wrap every file name, line number, method, class, variable, rule ID and code snippet in backticks. The chat and terminal render inline code in a different colour from the text, which is what makes them stand out. Do not use HTML colour tags or ANSI colour codes: they do not render and show up as clutter.

### Links to VS Code

Link each file affected with VS Code's URL scheme, which opens the file at that line: `vscode://file/<absolute path>:<line>`.

- Get the absolute path from the repository root (`git rev-parse --show-toplevel`) plus the file's path from `git diff`.
- Use forward slashes, including on Windows (`vscode://file/C:/repos/meal-planner/src/app.ts:74`), and encode spaces as `%20`.
- For a range of lines, link to the first line of the block.
- If the absolute path is not known (e.g. files pasted or attached in a chat), show the file and lines as plain inline code without a link, and do not invent a path.

### Full layout

```
## Dan Linter report

### 🔴 Not ready to commit
🔴 2 Block | 🟠 3 Warn | 🟣 1 Suggest | ⚪ 5 Pref

### 🔴 Block
- **🔴 `CTRL-02` - Endpoint attributes don't match the returns**
  - **File affected:** [`Controllers/RecipesController.cs`, lines `42`-`48`](vscode://file/C:/repos/meal-planner/Controllers/RecipesController.cs:42), in `Delete()`
  - **Description:** `Delete()` can return 409, but has no `[ProducesResponseType]` for it.
  - **PR comment to add:** "[BLOCK] Please add ProducesResponseType(StatusCodes.Status409Conflict)"
  - **Fix:** Add `[ProducesResponseType(StatusCodes.Status409Conflict)]` above the method.

### 🟠 Warn
- **🟠 `FE-15` - Data loading effect is hard to follow**
  - **File affected:** [`src/ui/Checklist.tsx`, lines `74`-`103`](vscode://file/C:/repos/meal-planner/src/ui/Checklist.tsx:74), in `RecipeChecklist`
  - **Description:** The `useEffect` runs to 30 lines, with fetching, parsing and error handling inside an inline async function.
  - **PR comment to add:** "[WARN] Messy! Please tidy"
  - **Fix:** Move the loading into a `useWorkbook` hook, so the effect is a few lines.

### 🟣 Suggest
- **🟣 `FE-13` - No return type on a public method**
  - **File affected:** [`src/services/validation.service.ts`, line `14`](vscode://file/C:/repos/meal-planner/src/services/validation.service.ts:14), in `validateString()`
  - **Description:** The method returns a boolean, but has no return type declared.
  - **PR comment to add:** "[SUGGEST] Please define method return type"
  - **Fix:** Consider adding `: boolean` after the parameter list.

### ⚪ Pref
- **⚪ `GEN-11` - No blank line before the return**
  - **File affected:** [`src/utils/calculations.js`, line `7`](vscode://file/C:/repos/meal-planner/src/utils/calculations.js:7), in `computeNutritionScore()`
  - **Description:** The `return` follows straight on from the end of the `for` loop.
  - **PR comment to add:** "[PREF] Please add a blank line after the loop"
  - **Fix:** Add a blank line between the loop and the `return`.

### 🔍 Worth a second look
- **🔍 Condition looks inverted**
  - **File affected:** [`AppCode/ShoppingListManager.cs`, line `187`](vscode://file/C:/repos/meal-planner/AppCode/ShoppingListManager.cs:187), in `PopulateIdsList()`
  - **Description:** `Count == 0` before `AddRange` means only empty lists are added.
  - **Fix:** Should this be `Count > 0`?

### Not checked
- `appsettings.json` (not a code file)

PDF report saved to .dan-linter/dan-linter-commit-2026-11-11-1430.pdf

Want me to fix these? I can do all 11, or just the Blocks and Warns.
```

Rules for the report:

- Leave out empty sections, but always show the verdict and counts.
- **Closing offer:** always end with an offer to fix, plus the offer to add the PR comments to the pull request when "Posting PR comments to Azure DevOps" applies. One finding: "Want me to fix this?". Several: "Want me to fix these?", naming how many, and offering the Blocks and Warns on their own when there are also Suggests or Prefs. If nothing was found, end with "Nothing to fix. Dan would approve!" instead.
- No em-dashes anywhere in the report or in fixed code comments.
- Tone: direct and friendly, like a senior colleague. Explain the why briefly when a rule might seem fussy.
- **Why it matters:** every rule in the rule files ends with a "Why it matters" line and an "Industry standard" line. Use them when a developer asks why a rule exists or how it fits industry practice, and say so plainly when the standard is "Team convention" rather than presenting house style as an industry rule. The PDF report shows each rule's "Why it matters" line automatically, once under each rule's heading in a file's findings.

## Rule index

| ID | Rule | Severity |
|---|---|---|
| GEN-01 | No hardcoded secrets | Block |
| GEN-02 | No commented-out code or debug output | Block |
| GEN-03 | TODOs reference a ticket | Suggest |
| GEN-04 | No magic numbers or strings; coefficients as named constants | Suggest |
| GEN-05 | Method size and nesting | Warn |
| GEN-06 | Names clear to someone new; method names say what they do | Warn |
| GEN-07 | Unused imports and variables | Block |
| GEN-08 | Redundant checks | Warn |
| GEN-09 | No empty constructors | Pref |
| GEN-10 | Deprecated APIs and outdated dependencies (Pref for Tailwind with `@company/ui`) | Suggest |
| GEN-11 | Blank line after a block | Pref |
| GEN-12 | No alignment padding | Warn |
| GEN-13 | Method layout: declarations, logic, actions, return | Pref |
| GEN-14 | No decorative comment padding | Suggest |
| GEN-15 | Duplicated code goes in a shared Utilities method | Warn |
| TEST-01 | One test per method, edge cases as commented blocks | Warn |
| TEST-02 | Shared test data in named constants | Warn |
| FE-01 | Import groups: External / Company UI / Internal Components | Warn |
| FE-02 | Code is real estate: 120 chars excluding indent (140 for markup) | Warn |
| FE-03 | Comment syntax | Suggest |
| FE-04 | Blank lines around commented code | Pref |
| FE-05 | Test file structure | Warn |
| FE-06 | Grouped class variables (Angular) | Pref |
| FE-07 | Constructor parameters alphabetical by name | Suggest |
| FE-08 | Methods grouped into `// #region`s | Pref |
| FE-09 | Template literals, not concatenation | Warn |
| FE-10 | Return the condition directly | Suggest |
| FE-11 | Strict equality | Warn |
| FE-12 | `const`, `let`, never `var` | Warn |
| FE-13 | Return types on public methods | Suggest |
| FE-14 | Braces on `if`, `for`, `while` | Warn |
| FE-15 | Readable hooks | Warn |
| CS-01 | Using groups: External / Internal Components | Warn |
| CS-02 | Code is real estate, including comments | Warn |
| CS-03 | `///` XML doc comments | Warn |
| CS-04 | Braces on `if`, `for`, `foreach`, `while` | Warn |
| CS-05 | Expression-bodied members | Warn |
| CS-06 | Keep the original exception | Block |
| CS-07 | `async`/`await`, not `ContinueWith` | Warn |
| CS-08 | Catch blocks log, or say why not | Block |
| CS-09 | Newer C# syntax, if supported | Pref |
| CS-10 | `#region`s in AppCode | Pref |
| CS-11 | String interpolation, not concatenation | Warn |
| CS-12 | Explicit types, not `var` (with exceptions) | Warn |
| CTRL-01 | Controllers have `[Route]` | Block |
| CTRL-02 | Endpoint attributes match the returns | Block |
| CTRL-03 | Controllers have public methods only | Warn |
| CTRL-04 | Unit test for every action | Block |
| CTRL-05 | Thin controllers: logic in AppCode | Warn |
| APP-01 | Unit test for every public AppCode method | Block |
| PY-01 | File header: author, version, purpose | Warn |
| PY-02 | Import groups: External / Internal Modules | Warn |
| PY-03 | Global variables at the top | Warn |
| PY-04 | Two blank lines between functions | Pref |
| PY-05 | Entry point at the bottom, `main()` just above it | Block |
| PY-06 | No dangerous calls | Block |
| PY-07 | Exception handling | Warn |
| PY-08 | f-strings, not concatenation | Warn |
| PY-09 | Open files with an encoding | Suggest |
| PY-10 | One naming style per file | Warn |
| PY-11 | Code is real estate: 120 chars excluding indent | Warn |
| CSS-01 | Imports at the top | Block |
| CSS-02 | One naming case: kebab-case | Warn |
| CSS-03 | Alphabetical order, with no reliance on order | Warn |
| CSS-04 | Blank line between entries | Pref |
| CSS-05 | No hardcoded inline styles (Suggest when the colour comes from the shared palette) | Warn |
| CSS-06 | Reduce style duplication | Warn |
| CSS-07 | Colours from shared variables | Warn |
| CSS-08 | `::ng-deep` at the bottom | Suggest |
| CSS-09 | Meaningful class names | Warn |
| CSS-10 | Nested styling is indented | Suggest |
| CSS-11 | `@media` blocks between the main styling and `::ng-deep` | Suggest |
| SEC-01 | No injection | Block |
| SEC-02 | Endpoints declare their access | Suggest |
| SEC-03 | Input is validated | Warn |
| SEC-04 | No raw HTML from data (Suggest for constant text) | Block |
| SEC-05 | No sensitive data in logs or errors | Warn |
| SEC-06 | No secrets in the frontend | Block |
| SEC-07 | Secure transport and crypto | Block |
| SEC-08 | Tight CORS | Warn |
| SEC-09 | No path traversal | Block |
| SEC-10 | No known-vulnerable packages | Warn |
| SEC-11 | Records are checked against the user | Block |
| PERF-01 | No queries or API calls in loops | Warn |
| PERF-02 | Bounded queries | Warn |
| PERF-03 | No blocking on async | Warn |
| PERF-04 | Reuse HttpClient | Warn |
| PERF-05 | Read-only queries don't track | Suggest |
| PERF-06 | Efficient lookups | Suggest |
| PERF-07 | No string building in loops | Suggest |
| PERF-08 | No wasted React renders | Suggest |
| PERF-09 | Small bundles | Suggest |
| PERF-10 | Don't do the same work twice | Suggest |
| DOC-01 | Commands and paths in docs match the repo | Warn |
| DOC-02 | Links in docs work | Warn |
| DOC-03 | Docs make sense to someone new | Warn |
| DOC-04 | Docs up to date | Warn |
| DOC-05 | No real credentials in doc examples | Block |
| DOC-06 | Tidy writing in docs | Pref |
