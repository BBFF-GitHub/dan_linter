# General rules (all files)

*Dan Code is Neat Code, and Happy Dan means Happy Life (even if he's no longer here)!*

Apply these to every file in the commit, alongside the stack-specific file: `csharp.md` or `frontend.md`.

Severity key: **Block** (absolutely must change), **Warn** (must change), **Suggest** (should change), **Pref** (could change). See "Severity levels" in `SKILL.md`.

---

## GEN-01 Hardcoded secrets (Block)

No passwords, API keys, tokens, connection strings or client secrets in code or committed config. They belong in user secrets, environment variables or Key Vault.

---

## GEN-02 Leftover debug code (Block)

No commented-out code, `console.log` / `Console.WriteLine` / `Debug.WriteLine` left in from debugging, or `debugger;` statements.

---

## GEN-03 TODOs need a ticket (Suggest)

A `TODO` or `FIXME` must reference a ticket, e.g. `// TODO MP-123: handle archived recipes`, so the work is tracked rather than forgotten.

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

---

## GEN-05 Method size and nesting (Warn)

Flag methods that do several unrelated jobs or nest more than three levels deep. Suggest splitting or returning early.

---

## GEN-06 Naming (Warn)

Names say what something is or does, clearly enough for someone new to the code. Flag vague names such as `data`, `temp`, `obj` or `x`, and home-made abbreviations. Well-known industry acronyms that the team and its documents already use (DORA, CFR, MTTR, ROI, SDLC, PBI) are fine.

- **Method names** must explain what the method does from the name alone: a verb plus what it acts on, e.g. `CalculateDomainScores`, `BuildInsightPrompt`. Flag names like `Handle`, `Process`, `DoWork`, `Run2` or `Helper`, where you have to read the body to know what happens.
- **Short names are forgivable** for lambda parameters (`s => s.Name`) and for loop variables in short loops (`for (int i = 0; ...)`, `foreach (Risk r in risks)`). In a loop body longer than about 10 lines, suggest a fuller name as a Pref.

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

---

## GEN-07 Unused imports and variables (Block)

Remove any import or `using` whose names are not referenced anywhere else in the file. In Angular, also check the `imports: [...]` array of standalone components. The same goes for local variables that are assigned but never read, e.g. a `Range` that is built and configured but never used.

Bad (`ConfirmationDialog` is never used):
```ts
import { ComponentCanDeactivate } from "../shared/guards/component-can-deactivate.guard";
import { ConfirmationDialog } from "app/reusable-components/confirmation-dialog/confirmation-dialog.component";
```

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

---

## GEN-09 No empty constructors (Pref)

Remove constructors that take no parameters and do nothing, e.g. `constructor() { }` in TypeScript or `public MyClass() { }` in C#. The class works the same without them.

---

## GEN-10 Deprecated APIs and outdated dependencies (Suggest)

Point out deprecated APIs (e.g. `document.execCommand("copy")`, replaced by `navigator.clipboard`) and dependencies that are well behind their current version. It is only ever a Suggest, never higher: upgrading can cause more problems than it solves, so mention it once and leave the decision to the developer.

**Exception: Tailwind with a shared UI library pinned to an older version.** The team's Tailwind UI library (`@company/ui` and its sister packages) is currently built for Tailwind 3.4, so a project using it is pinned to Tailwind 3.4 on purpose. If the project uses that library, report an outdated Tailwind version as a **Pref**, not a Suggest, and say why: upgrade only once the library supports the newer version. Every other GEN-10 finding stays a Suggest.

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

---

## GEN-15 Duplicated code (Warn)

Flag blocks of roughly five or more lines that do the same job in two or more places, whether in the same file or across files in scope, even if variable names differ. Suggest one shared method in a Utilities class (C#: the AppCode companion class; frontend: a utility module, service or custom hook), called from each place. This is code real estate too: one copy to maintain, test and bill.

In a commit review, check the changed code against the rest of its file and any obvious matches elsewhere in the repo. In a repo audit, compare across files, and list every location in the finding.

Bad: three controllers each loading a meal plan, checking it exists, checking the user can access it, and returning `NotFound()` or `Forbid()`, written out in full each time.

Good: `MealPlansUtilities.LoadForUser(db, id, CurrentUser, ct)` called from all three.

---

## TEST-01 One test per method, edge cases inside (Warn)

Each method under test gets **one** test, named after the method. Its edge cases go inside that test as separate blocks, each starting with a comment saying what the case is, with a blank line between blocks. Do not split edge cases into separate tests.

- C#: one `[TestMethod]` per method, named the same as the method. See CTRL-04 and APP-01 in `csharp.md`.
- Frontend: one `it("--> <Method Name> method", ...)` per method. See FE-05 in `frontend.md`.

Why: the test file reads as a map of the class, one entry per method, and every case for a method can be found in one place.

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

Why: fewer and shorter lines, and when the data shape changes it is updated in one place.

