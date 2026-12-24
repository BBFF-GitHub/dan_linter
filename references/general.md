# General rules (all files)

*Dan Code is Neat Code, and Happy Dan means Happy Life!*

Apply these to every file in the commit, alongside the stack-specific file: `csharp.md` or `frontend.md`.

Severity key: **Block** (absolutely must change), **Warn** (must change), **Suggest** (should change), **Pref** (could change). See "Severity levels" in `SKILL.md`.

---

## GEN-01 Hardcoded secrets (Block)

No passwords, API keys, tokens, connection strings or client secrets in code or committed config. They belong in user secrets, environment variables or Key Vault.

**Why it matters:** Anything committed is copied into every clone, build log and backup, and stays in the history after it is deleted, so a leaked key has to be treated as compromised and replaced.

**Industry standard:** CWE-798 (use of hard-coded credentials); OWASP Secrets Management Cheat Sheet.

---

## GEN-02 Leftover debug code (Block)

No commented-out code, `console.log` / `Console.WriteLine` / `Debug.WriteLine` left in from debugging, or `debugger;` statements.

**Why it matters:** Commented-out code leaves readers guessing whether it still matters (source control already keeps the old version), and leftover debug output can leak data into the browser console or logs.

**Industry standard:** SonarQube "Sections of code should not be commented out" (S125); ESLint `no-console` and `no-debugger`; CWE-489 (active debug code).

---

## GEN-03 TODOs need a ticket (Suggest)

A `TODO` or `FIXME` must reference a ticket, e.g. `// TODO MP-123: handle archived recipes`, so the work is tracked rather than forgotten.

**Why it matters:** A TODO with no ticket is invisible to planning, so it is usually forgotten. A ticket number means the work is tracked and anyone can find the context.

**Industry standard:** SonarQube "Track uses of TODO tags" (S1135).

---

## GEN-04 Magic numbers and strings (Suggest)

Values with meaning (limits, timeouts, status names, URLs) go in a named constant or config, not inline. Obvious values such as `0`, `1` and `""` are fine.

This includes model coefficients and tuning values in calculation code: gather them as named constants at the top of the file, so every tunable number sits in one place and the calculations read as formulas.

Bad:
```js
const ltGain = { high: 0.60, med: 0.35, low: 0.15 }[promptQ];
const ctPct = Math.min(eff * ctGain, 0.75);
```

Good:
```js
// Model coefficients
const LEAD_TIME_GAIN = { high: 0.60, med: 0.35, low: 0.15 };
const MAX_CYCLE_TIME_GAIN = 0.75;
...
const leadTimeGain = LEAD_TIME_GAIN[promptQuality];
const cycleTimeGainPct = Math.min(effectiveImpact * cycleTimeGain, MAX_CYCLE_TIME_GAIN);
```

**Why it matters:** A bare number or string gives no clue what it means or why it has that value, and when it is repeated every copy has to be found to change it. A named constant explains itself and changes in one place.

**Industry standard:** SonarQube "Magic numbers should not be used" (S109); ESLint `no-magic-numbers`.

---

## GEN-05 Method size and nesting (Warn)

Flag methods that do several unrelated jobs or nest more than three levels deep. Suggest splitting or returning early.

**Why it matters:** Long, deeply nested methods are where bugs hide: every level of nesting is another condition to hold in your head, and they are hard to test. Smaller methods that return early are easier to follow.

**Industry standard:** SonarQube "Cognitive Complexity of methods should not be too high" (S3776) and "Control flow statements should not be nested too deeply" (S134); ESLint `max-depth`.

---

## GEN-06 Naming (Warn)

Names say what something is or does, clearly enough for someone new to the code. Flag vague names such as `data`, `temp`, `obj` or `x`, and home-made abbreviations. Well-known industry acronyms that the team and its documents already use (DORA, CFR, MTTR, ROI, SDLC, PBI) are fine.

- **Method names** must explain what the method does from the name alone: a verb plus what it acts on, e.g. `CalculateDomainScores`, `BuildInsightPrompt`. Flag names like `Handle`, `Process`, `DoWork`, `Run2` or `Helper`, where you have to read the body to know what happens.
- **Short names are forgivable** for lambda parameters (`s => s.Name`) and for loop variables in short loops (`for (int i = 0; ...)`, `foreach (Risk r in risks)`). In a loop body longer than about 10 lines, suggest a fuller name as a Pref.
- **Exception: names that mirror another tool's data.** When properties, record parameters or fields take their names from data another tool or system produces or reads (JSON keys, an external API's fields, CSV headers, a file format), do not flag them under GEN-06, and do not suggest renaming them, even with `JsonPropertyName` or a mapping attribute. Renaming them can break the import or export, or drift from the other tool's format. Signs of this: models used to read or write an export file, an import endpoint, or a comment naming the source format. If the source is not obvious, mention it under "Worth a second look" as a question, rather than as a finding.

Bad:
```js
const ltGain = { high: 0.60, med: 0.35, low: 0.15 }[promptQ];
const fwBizVal = Math.round(velPct * 100);
const eff = pq * adoption;
```

Good:
```js
const leadTimeGain = { high: 0.60, med: 0.35, low: 0.15 }[promptQuality];
const flywheelBusinessValue = Math.round(velocityGainPct * 100);
const effectiveImpact = promptQualityScore * adoption;
```

**Why it matters:** Code is read far more often than it is written, and a name is often the only documentation a reader gets. A vague name makes everyone after you work out its meaning again.

**Industry standard:** Microsoft .NET Framework Design Guidelines on naming (favour readability over brevity, avoid abbreviations); PEP 8 naming conventions.

---

## GEN-07 Unused imports and variables (Block)

Remove any import or `using` whose names are not referenced anywhere else in the file. In Angular, also check the `imports: [...]` array of standalone components. The same goes for local variables that are assigned but never read, e.g. a `Range` that is built and configured but never used.

Bad (`ConfirmationDialog` is never used):
```ts
import { ComponentCanDeactivate } from "../shared/guards/component-can-deactivate.guard";
import { ConfirmationDialog } from "app/reusable-components/confirmation-dialog/confirmation-dialog.component";
```

**Why it matters:** Unused imports and variables mislead readers into thinking they matter, can hide a bug (a value worked out and then never used), and in the frontend can pull whole libraries into the bundle.

**Industry standard:** .NET `IDE0005` (unnecessary using directive) and `IDE0059` (unnecessary value assignment); ESLint `no-unused-vars`; Pyflakes `F401`.

---

## GEN-08 Redundant checks (Warn)

Flag conditions that repeat what an earlier part of the same check already guarantees.

Bad (`!str` already covers null, undefined and empty):
```ts
if (!str || str == null || !str.length)
  return false;

if (str.length == 0 || str.replace(/\s/g, '').length == 0)
  return false;
```

Good:
```ts
if (!str || !str.trim()) return false;
```

**Why it matters:** A check that can never change the outcome makes readers wonder what case it guards against, and suggests the author was unsure what the code does.

**Industry standard:** SonarQube's rules on conditions that are always true or always false.

---

## GEN-09 No empty constructors (Pref)

Remove constructors that take no parameters and do nothing, e.g. `constructor() { }` in TypeScript or `public MyClass() { }` in C#. The class works the same without them.

**Why it matters:** An empty constructor is noise: the class behaves exactly the same without it.

**Industry standard:** typescript-eslint `no-useless-constructor`; SonarQube's rule on redundant constructors.

---

## GEN-10 Deprecated APIs and outdated dependencies (Suggest)

Point out deprecated APIs (e.g. `document.execCommand("copy")`, replaced by `navigator.clipboard`) and dependencies that are well behind their current version. It is only ever a Suggest, never higher: upgrading can cause more problems than it solves, so mention it once and leave the decision to the developer.

**Exception: Tailwind with a shared UI library pinned to an older version.** The team's Tailwind UI library (`@company/ui` and its sister packages) is currently built for Tailwind 3.4, so a project using it is pinned to Tailwind 3.4 on purpose. If the project uses that library, report an outdated Tailwind version as a **Pref**, not a Suggest, and say why: upgrade only once the library supports the newer version. Every other GEN-10 finding stays a Suggest.

**Why it matters:** Deprecated APIs will eventually be removed, and old dependencies miss bug and security fixes. Flagging them early lets the team plan upgrades rather than be forced into them.

**Industry standard:** OWASP Top 10:2025 A03 Software Supply Chain Failures, which covers outdated components.

---

## GEN-11 Blank line after a block (Pref)

When a loop or multi-line block (`for`, `foreach`, `while`, `if`, `try`, `using`) ends, leave a blank line before the next statement, e.g. the `return` that follows a loop. Not needed when the next line is `else`, `catch`, `finally` or another closing brace.

Bad:
```js
  for (let s = 1; s <= 10; s++) {
    const answers = sdlcAnswers[s] || [];
    answers.forEach(a => { total += a; max += 2 });
  }
  return max ? total / max : 0;
```

Good:
```js
  for (let s = 1; s <= 10; s++) {
    const answers = sdlcAnswers[s] || [];
    answers.forEach(a => { total += a; max += 2 });
  }

  return max ? total / max : 0;
```

**Why it matters:** A blank line after a block marks where its work ends, so the next step reads as a separate thought rather than part of the loop.

**Industry standard:** Team convention. ESLint `padding-line-between-statements` can enforce it in JavaScript and TypeScript.

---

## GEN-12 No alignment padding (Warn)

One space after a `:`, and one space either side of `=`. Do not pad with extra spaces to line values, `=` signs or trailing comments up in columns. This is a common habit of AI-generated code, and the alignment breaks as soon as a longer name is added.

Bad:
```js
pq:           effectivePQ,
promptQ:      pqLabel,
aiInc:        aiIncScore  >= 0.5,
```

Good:
```js
pq: effectivePQ,
promptQ: pqLabel,
aiInc: aiIncScore >= 0.5,
```

**Why it matters:** Column alignment looks tidy until a longer name is added. Then every aligned line has to change, which bloats the diff and hides the real change in review.

**Industry standard:** PEP 8 (no extra spaces around an assignment to line it up with another); ESLint `no-multi-spaces`; the default .NET formatting settings.

---

## GEN-13 Method layout (Pref)

Saving lines must never make code look cramped. Lay out the body of a method in these stages, in this order, with a blank line between each one:

1. **Variable declarations**
2. **Logic**: conditions, calculations, loops
3. **Actions**: saving, calling services, updating state
4. **Return statement**

Leave out any stage a method does not need. A guard clause can sit directly under the declaration it checks (`if (recipe is null) return NotFound();`). Variables that hold the result of an action, such as a query result, can be declared in the actions stage. Methods of three lines or fewer are exempt. Blank lines cost nothing in SonarCloud, so this does not conflict with FE-02 or CS-02.

Bad (no breathing space):
```csharp
Recipe? recipe = await db.Recipes.FirstOrDefaultAsync(r => r.Id == id, ct);
if (recipe is null) return NotFound();
int inUse = await db.MealPlans.CountAsync(m => m.RecipeIds.Contains(id), ct);
if (inUse > 0) return Conflict();
db.Recipes.Remove(recipe);
await db.SaveChangesAsync(ct);
return NoContent();
```

Good:
```csharp
Recipe? recipe = await db.Recipes.FirstOrDefaultAsync(r => r.Id == id, ct);
if (recipe is null) return NotFound();

int inUse = await db.MealPlans.CountAsync(m => m.RecipeIds.Contains(id), ct);
if (inUse > 0) return Conflict();

db.Recipes.Remove(recipe);
await db.SaveChangesAsync(ct);

return NoContent();
```

**Why it matters:** When every method follows the same shape (declare, work out, act, return), readers know where to look for each part.

**Industry standard:** Team convention.

---

## GEN-14 No decorative comment padding (Suggest)

Comments carry words, not decoration. Flag comment lines padded with runs of dashes, equals signs, asterisks or similar to make them all the same length or to draw dividers, a common habit of AI-generated code. Use a plain comment, or a region (FE-08, CS-10) if the code needs dividing into sections.

Bad:
```csharp
// ---- Meal plan DTOs ----------------------------------------
// ---- Request bodies -----------------------------------------
```

Good:
```csharp
// Meal plan DTOs
// Request bodies
```

**Why it matters:** Banner and divider comments carry no information, break as soon as the text changes length, and are a tell-tale sign of unreviewed AI output.

**Industry standard:** Clean Code (Robert C. Martin), which lists banners and position markers as noise comments.

---

## GEN-15 Duplicated code (Warn)

Flag blocks of roughly five or more lines that do the same job in two or more places, whether in the same file or across files in scope, even if variable names differ. Suggest one shared method in a Utilities class (C#: the AppCode companion class; frontend: a utility module, service or custom hook), called from each place. This is code real estate too: one copy to maintain, test and bill.

In a commit review, check the changed code against the rest of its file and any obvious matches elsewhere in the repo. In a repo audit, compare across files, and list every location in the finding.

Bad: three controllers each loading a meal plan, checking it exists, checking the user can access it, and returning `NotFound()` or `Forbid()`, written out in full each time.

Good: `MealPlansUtilities.LoadForUser(db, id, CurrentUser, ct)` called from all three.

**Why it matters:** Duplicated code means every fix and change has to be made in several places, and sooner or later one copy gets missed.

**Industry standard:** The DRY principle ("Don't Repeat Yourself", The Pragmatic Programmer); SonarQube's duplicated blocks check.

---

## TEST-01 One test per method, edge cases inside (Warn)

Each method under test gets **one** test, named after the method. Its edge cases go inside that test as separate blocks, each starting with a comment saying what the case is, with a blank line between blocks. Do not split edge cases into separate tests.

- C#: one `[TestMethod]` per method, named the same as the method. See CTRL-04 and APP-01 in `csharp.md`.
- Frontend: one `it("--> <Method Name> method", ...)` per method. See FE-05 in `frontend.md`.

**Why it matters:** The test file reads as a map of the class, one test per method, with every case for a method in one place.

**Industry standard:** Team convention. Many guides, including Microsoft's unit testing best practices, prefer one test per scenario; this team chose one per method so test files are easier to navigate.

---

## TEST-02 Shared test data (Warn)

Test data used more than once in a test file goes in a named constant at the top of the file (frontend: a `const` inside the outer `describe`; C#: a `private static readonly` field on the test class), and each test refers to it. Test files follow the same line length limits as everything else (FE-02, CS-02), with no exemption for test data.

Bad (the same rows pasted into several tests):
```ts
component.auditTrailEvents = [{ clientName: "-", projectName: "-", userName: "-", timestamp: "2024-04-11T08:48:00.000",
  source: "N/A;N/A", changeDetail: "detail", event: "-" }, ...];
...
req.flush([{ clientName: "-", projectName: "-", userName: "-", timestamp: "2024-04-11T08:48:00.000",
  source: "N/A;N/A", changeDetail: "detail", event: "-" }, ...]);
```

Good:
```ts
const auditTrailRow = { clientName: "-", projectName: "-", userName: "-", source: "Web app;Mobile app",
  changeDetail: "detail", event: "-" };
const twoAuditTrailEvents = [{ ...auditTrailRow, timestamp: "2024-04-11T08:48:00.000", source: "N/A;N/A" },
  { ...auditTrailRow, timestamp: "2024-04-11T08:49:00.000" }];
...
component.auditTrailEvents = [...twoAuditTrailEvents];
```

**Why it matters:** Shared data in named constants means fewer, shorter lines, and when the data changes shape it is updated in one place rather than in every test.

**Industry standard:** Microsoft's unit testing best practices (avoid magic strings in tests); the same idea as GEN-04.
