# Documentation rules (Markdown files)

Applies to `.md` files in `docs/`, the repo root (e.g. `README.md`) and anywhere else in scope. GEN-01 (no secrets) and GEN-03 (TODOs need a ticket) from `general.md` also apply; the other general rules are about code and do not.

The aim is that the docs make sense to a developer new to the repo, and match what is actually in it. Check claims against the repo rather than taking them on trust.

Severity key: **Block** (absolutely must change), **Warn** (must change), **Suggest** (should change), **Pref** (could change). See "Severity levels" in `SKILL.md`.

---

## DOC-01 Commands and paths match the repo (Warn)

Every command, script name, file path, project name and environment variable mentioned in the docs exists in the repo. Check against `package.json` scripts, `.csproj` and `.sln` names, folder names and `.env.example`.

Bad: the README says `npm run start:dev`, but `package.json` only has `dev` and `build`.

**Why it matters:** Wrong commands or paths waste a new developer's first day, and they stop trusting the rest of the docs.

**Industry standard:** Write the Docs "docs as code" practice: docs reviewed and kept in step with the code.

---

## DOC-02 Links work (Warn)

Relative links point at files and headings that exist. Flag links to files that have moved or been deleted, and anchors (`#setup`) with no matching heading. External links are not checked.

**Why it matters:** A broken link is a dead end for someone who is already stuck.

**Industry standard:** Write the Docs; link checkers such as `markdown-link-check` can automate it.

---

## DOC-03 Makes sense to someone new (Warn)

The main README explains, in this order: what the repo is for, how to get it running locally, how to run the tests, and where to find anything else. Steps are in the order they need doing, nothing is assumed (e.g. "set up the database" with no instructions), and acronyms are spelled out on first use unless they are everyday team terms (API, CI, DORA).

**Why it matters:** The README is the first thing a new developer reads. If it does not get them running quickly, they interrupt someone instead.

**Industry standard:** GitHub's guidance on READMEs; Write the Docs.

---

## DOC-04 Up to date (Warn)

Flag docs that describe things the code no longer does: removed endpoints or features, renamed projects, old framework or runtime versions (compare with `TargetFramework` and `package.json`), or screenshots of UI that has changed.

**Why it matters:** Out-of-date docs are worse than none, because people follow them.

**Industry standard:** Write the Docs "docs as code" practice.

---

## DOC-05 No real credentials in examples (Block)

Examples use placeholders (`<your-api-key>`), never real keys, passwords, connection strings or tenant IDs. This is GEN-01, applied to docs.

**Why it matters:** Docs are copied, pasted and shared more widely than code, so a real key in an example leaks further.

**Industry standard:** CWE-798 (hard-coded credentials); GitHub secret scanning looks for exactly this.

---

## DOC-06 Tidy writing (Pref)

- Headings in sentence case: capital on the first word and proper nouns only.
- No em-dashes; use a comma, colon or full stop.
- Code blocks have a language tag (` ```bash `, ` ```csharp `) so they highlight.
- One `#` title per file.

**Why it matters:** Clear, consistent writing is quicker to read and easier to trust.

**Industry standard:** The Google developer documentation style guide and the Microsoft Writing Style Guide.
