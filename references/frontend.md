# Frontend rules (Angular, TypeScript, React, Tailwind)

Applies to `.ts`, `.tsx`, `.js`, `.jsx` and Angular `.html` templates. Run the rules in `general.md` as well.

Severity key: **Block** (absolutely must change), **Warn** (must change), **Suggest** (should change), **Pref** (could change). See "Severity levels" in `SKILL.md`.

## Contents

- FE-01 Import structure (Warn)
- FE-02 Code is real estate (Warn)
- FE-03 Comments (Suggest)
- FE-04 Spacing around commented code (Pref)
- FE-05 Test file structure (Warn)
- FE-06 Grouped class variables (Pref)
- FE-07 Constructor parameters in alphabetical order (Suggest)
- FE-08 Methods grouped into regions (Pref)
- FE-09 Template literals, not concatenation (Warn)
- FE-10 Return the condition directly (Suggest)
- FE-11 Strict equality (Warn)
- FE-12 const, let, never var (Warn)
- FE-13 Return types on public methods (Suggest)
- FE-14 Braces on if, for and while (Warn)
- FE-15 Readable hooks (Warn)

---

## FE-01 Import structure (Warn)

Imports sit at the top of the file in up to three labelled groups, in this order, with one blank line between groups. Leave out the label of any group with no imports.

1. `// External Components`: third-party packages (`react`, `rxjs`, `@angular/core`, `lodash` etc.)
2. The in-house UI component library the app is built on:
   - new stack (React, Tailwind): `// Company UI Tailwind`, for anything from `@company/ui`
   - old stack (Angular): `// PrimeNG Components`, for anything from `primeng/...`
3. `// Internal Components`: files within the project (relative paths such as `./icons`, `../services/api`, or `app/...`)

Labels always say "Components", never "Modules": flag `//External Modules`, `//Internal Modules` and similar.

Within each group, sort the import lines alphabetically (case-insensitive) by the first name imported, not by the module path. Names inside the braces are also alphabetical.

Bad:
```tsx
import { Input } from "@company/ui";
import { useRef, useState } from "react";
import { ChevronDownIcon } from "./icons";
import { useOutsideClick } from "./useOutsideClick";
import { inputClass } from "./ui";
```

Good:
```tsx
// External Components
import { useRef, useState } from "react";

// Company UI Tailwind
import { Input } from "@company/ui";

// Internal Components
import { ChevronDownIcon } from "./icons";
import { inputClass } from "./ui";
import { useOutsideClick } from "./useOutsideClick";
```

**Why it matters:** A consistent structure shows at a glance what a file depends on, and whether it pulls in anything outside the approved libraries.

**Industry standard:** ESLint `import/order` (eslint-plugin-import) groups imports in a similar way; the labels are a team convention.

---

## FE-02 Code is real estate (Warn)

SonarCloud is licensed per line of code analysed, so unnecessary lines cost money. Condense code that has been spread over many lines when it fits on fewer.

- Maximum line length is **120 characters, not counting indentation**. Measure from the first non-whitespace character to the end of the line.
- **Markup lines** (JSX, HTML and Angular templates) get 20 more: **140 characters**, or 150 for a single unbreakable item.
- Collapse a construct onto one line when the result fits within the limit.
- When it does not fit, pack as much as fits on each line rather than putting one item per line.
- Exception: a line may run to **130 characters** (not counting indentation) when the overflow is a single unbreakable item, such as a URL or message, and splitting it would add lines. Anything over 130 must be split onto a new line regardless. Long regular expressions are also exempt from the 130 cap, provided the pattern is moved into a named constant, e.g. `const EMAIL_PATTERN = /.../;`, rather than written inline.
- Applies to component, service, hook and utility logic (parameter lists, destructuring, function calls, object literals built inside logic) and to markup (pack several attributes per line).

**Where FE-02 does not apply at all.** Do not flag layout of any kind in:

- type definitions: `interface`, `type` aliases and `enum`s (e.g. `src/api/types.ts`)
- config files: `*.config.js` / `*.config.ts` (`postcss.config.js`, `tailwind.config.js`, `vite.config.ts`) and similar settings objects
- constant data defined at the top level of a file: lookup tables, option lists, feature lists and similar `const` arrays or objects, laid out one entry per line so they read as a list

**Long lines that are never split.** These may run past any limit, because splitting them is risky or makes them harder to read. Do not flag their length, but still flag code around them that could be condensed onto fewer lines:

- SVG data: `d="..."` path data, `points`, `viewBox` and other SVG attributes
- long `className` / `class` lists (Tailwind)
- long user-facing text: labels, messages, help text
- prompt text for Claude or other AI models, e.g. a prompt built in a template literal
- These rules take precedence over formatter defaults. Do not suggest Prettier or reformat to its style; if a project already uses one, flag that its settings conflict with this rule rather than following them.

Bad (8 lines):
```tsx
export default function MultiSelect({
  options,
  value,
  onChange,
  placeholder,
  label,
  summary,
}: {
```

Good (1 line):
```tsx
export default function MultiSelect({ options, value, onChange, placeholder, label, summary }: {
```

Bad (7 lines):
```tsx
<input
  type="checkbox"
  checked={value.includes(o.id)}
  onChange={() => toggle(o.id)}
  className="accent-brand"
/>
```

Good (1 line):
```tsx
<input type="checkbox" checked={value.includes(o.id)} onChange={() => toggle(o.id)} className="accent-brand" />
```

**Why it matters:** SonarCloud is licensed per line of code analysed, so needless lines cost money, and denser code is quicker to scan once the team is used to it.

**Industry standard:** Team convention, driven by SonarCloud's lines-of-code pricing. Enforceable with ESLint `max-len` or Prettier's `printWidth`.

---

## FE-03 Comments (Suggest)

Any comment is better than no comment, so this rule is light touch. Never ask a developer to remove a useful comment because of its style.

- Single-line comments use `//` followed by a space: `// Accessible name for the control`.
- Comments spanning more than one line use `/** ... */`.
- A one-line `/** ... */` is acceptable on exported props, interfaces and functions, because editors show those as hover tooltips. Elsewhere, suggest `//` instead.

Bad:
```tsx
//Dropdown with checkboxes and a filter box
const items = ...
```

Good:
```tsx
// Dropdown with checkboxes and a filter box
const items = ...
```

**Why it matters:** Consistent comment syntax makes comments easy to spot, and editors show `/** */` comments as tooltips wherever the code is used.

**Industry standard:** TSDoc and JSDoc for `/** */` comments; ESLint `spaced-comment`.

---

## FE-04 Spacing around commented code (Pref)

A comment and the code it describes form a block. Leave one blank line above and one blank line below that block. The blank line can be dropped where the block is directly followed by a closing bracket.

Bad:
```tsx
placeholder: string;
// Accessible name for the control, e.g. "Saved recipes".
label: string;
// Short text for the closed control instead of every selected name, e.g. "All phases".
summary?: string;
```

Good:
```tsx
placeholder: string;

// Accessible name for the control, e.g. "Saved recipes".
label: string;

// Short text for the closed control instead of every selected name, e.g. "All phases".
summary?: string;
```

**Why it matters:** Blank lines around a commented block make the comment a signpost for the code it explains. SonarCloud does not bill blank lines or comments, so this costs nothing.

**Industry standard:** Team convention.

---

## FE-05 Test file structure (Warn)

Test files (`*.spec.ts`, `*.test.ts`, `*.test.tsx`) follow TEST-01 in `general.md`, laid out as:

- an outer `describe("<file name> tests", ...)` holding the shared `beforeEach` set-up
- an inner `describe("--> <file name> method tests", ...)`
- a first `it("--> Component should be defined", ...)` check
- then one `it("--> <Method Name> method", ...)` per method, with each edge case as a comment-labelled block

Every public method of the component, service or hook under test has its own `it`. When a commit adds or changes a method, flag it if the spec file has no matching `it`.

Good:
```ts
describe("event-log.component.ts tests", () => {

  let component: EventLogComponent;
  let httpMock: HttpTestingController;

  beforeEach(() => {
    ...
  });

  describe("--> event-log.component method tests", () => {
    it("--> Component should be defined", () => {
      expect(component).toBeDefined();
      expect(httpMock).toBeDefined();
    });

    it("--> User Access Check method", () => {
      // Check valid user
      spyOn(component.router, "navigateByUrl");
      component.security.userRoles = ["guest", "user"];
      component.userAccessCheck();
      expect(component.router.navigateByUrl).toHaveBeenCalledTimes(0);

      // Check invalid user
      component.security.userRoles = ["guest"];
      component.userAccessCheck();
      expect(component.router.navigateByUrl).toHaveBeenCalledTimes(1);
    });
  });
});
```

Repeated test data is covered by TEST-02 in `general.md`.

**Why it matters:** A predictable layout means anyone can open a test file and find the set-up, and the test for a given method, straight away.

**Industry standard:** Team convention, built on the `describe` / `it` / `beforeEach` structure of Jasmine and Jest.

---

## FE-06 Grouped class variables (Pref)

Applies to Angular components. Class-wide variables sit at the top of the class in labelled groups, in this order, with one blank line between groups. Leave out any group with nothing in it.

1. `// Declare scroll variables`: scroll behaviour, e.g. scroll event `Subject`s
2. `// Declare array variables`: arrays and objects holding lists of data
3. `// Declare and initialise button hover variables`: hover flags such as `addBtnHover`
4. `// Declare and assign PrimeNG table variables`: table set-up such as `mainTableHeight`, `pageLength`
5. `// Declare and assign other variables`: everything else

Flag variables in the wrong group (e.g. a non-array `tally: any` under array variables) and variables declared elsewhere in the class.

Good:
```ts
export class RiskRegisterComponent implements OnInit, ComponentCanDeactivate {

  // Declare scroll variables
  scrollRiskEvents: Subject<void> = new Subject<void>();

  // Declare array variables
  items: any[] = [];
  searchWidgets: SearchWidget[] = [];

  // Declare and initialise button hover variables
  addBtnHover: boolean = false;

  // Declare and assign PrimeNG table variables
  mainTableHeight: string = "67vh";
  pageLength: number = 10;

  // Declare and assign other variables
  spinner: boolean = false;
  tally: any;
```

**Why it matters:** Grouping class variables by kind gives a long Angular component a readable contents page at the top.

**Industry standard:** Team convention, in line with the Angular style guide's long-standing advice to put properties before methods.

---

## FE-07 Constructor parameters in alphabetical order (Suggest)

Injected services in a constructor are listed alphabetically (case-insensitive) by **variable name**, not by type, and packed per FE-02.

Bad (`dt` before `datePipe`, `dialog` and `toast` out of place):
```ts
constructor(private audio: AudioService, public client: ClientService, private dt: DataTableService,
  private datePipe: DatePipe, public excel: ExcelService, private kmsService: KmsService, private dialog: MatDialog,
  private toast: MessageService, public project: ProjectService, ...) { }
```

Good:
```ts
constructor(private audio: AudioService, public client: ClientService, private datePipe: DatePipe,
  private dialog: MatDialog, private dt: DataTableService, public excel: ExcelService,
  private globalState: GlobalStateService, private http: HttpService, private kmsService: KmsService,
  public project: ProjectService, public security: SecurityService, public shortcutKeys: ShortcutKeysService,
  private sortPipe: SortPipe, private toast: MessageService, public uiSettings: UiSettingsService,
  public utils: UtilitiesService) { }
```

**Why it matters:** Alphabetical order makes it quick to see whether a service is injected, and avoids merge conflicts from everyone adding to the end of the list.

**Industry standard:** Team convention.

---

## FE-08 Methods grouped into regions (Pref)

Applies to components, services and unit test files. Every method (or, in test files, every `it`) sits inside a region. Regions use VS Code's folding markers so they collapse in the editor, and appear in this order, using only the ones that apply:

1. Setup methods (`ngOnInit`, `ngAfterViewInit`, `canDeactivate`, `setup`)
2. Action list variable declaration
3. Populate headers methods
4. Page dynamic styling methods (font size, colours, hologram status)
5. `<Page>` methods, named after what the page shows, e.g. `Risks methods` (the R of CRUD)
6. Create functionality methods
7. Edit functionality methods
8. Delete functionality methods
9. Search and filter methods
10. Dialog action methods
11. Shortcut keys methods
12. Resize methods

Extra regions are fine where a page needs them (e.g. `Import and export methods`, `Comments methods`); place them after the nearest related region. Services and test files will not have most of the sections above, so they group by function instead (e.g. `Copy to clipboard methods`, `Format date and time methods`, `Validation methods`), keeping to the order above for any that do match. In test files, the regions mirror those of the file under test. Flag methods outside any region, regions out of order, and regions that are opened but never closed. Other section-divider styles, such as `/* ---------------- data loading ---------------- */` banners or `//Region:` / `//REGION:` comments, are converted to `// #region`.

In React function components, regions hold state and hooks as well as functions. Group them by what they do (e.g. `Data loading`, `UI state`, `Derived values`, `Actions`, `Render`), keeping to the order above for any that match the list.

Good:
```ts
// #region Setup methods
ngOnInit() { this.setup(); }

ngAfterViewInit() { setTimeout(() => this.updateTableRowsAndSize(), 1); }
// #endregion

// #region Page dynamic styling methods
getFontSize() { return this.uiSettings.getFontSize(); }
// #endregion
```

**Why it matters:** Regions make a long component navigable: it collapses to an outline, and anyone can find the logic they need without reading the whole file.

**Industry standard:** Team convention, using VS Code's `// #region` folding markers.

---

## FE-09 Template literals, not concatenation (Warn)

When text and variables are combined, use a template literal rather than `+`.

Bad:
```ts
return this.http.get(AppSettings.api + "Risk/Get?clientId=" + this.clientId + "&projectId=" + this.projId);
```

Good:
```ts
return this.http.get(`${AppSettings.api}Risk/Get?clientId=${this.clientId}&projectId=${this.projId}`);
```

**Why it matters:** Template literals read in the order the text appears, avoid missing-space bugs, and are easier to change than a chain of `+`.

**Industry standard:** ESLint `prefer-template`.

---

## FE-10 Return the condition directly (Suggest)

Where a method checks a condition only to `return false` and then `return true`, suggest returning the condition itself. Only suggest it where the result stays easy to read: do not force several checks into one dense line just to save lines.

Bad (12 lines):
```ts
validateDate(dt: any) {
  if (!dt || dt == null)
    return false;

  var temp = Date.parse(dt);
  var date = new Date(temp);

  if (!this.standardDateValidation(date))
    return false;

  return true;
}
```

Good (3 lines):
```ts
validateDate(dt: any): boolean {
  return !!dt && this.standardDateValidation(new Date(Date.parse(dt)));
}
```

**Why it matters:** Returning the condition says what the method checks in one place, rather than spreading it across an `if`, a `return false` and a `return true`.

**Industry standard:** SonarQube "Return of boolean expressions should not be wrapped into an if-then-else statement".

---

## FE-11 Strict equality (Warn)

Use `===` and `!==`, not `==` and `!=`, which coerce types in surprising ways (`0 == ""` is true). The one exception is `x == null` / `x != null`, which deliberately checks for both `null` and `undefined` in one go.

**Why it matters:** `==` converts types before comparing, so `0 == ""` is true, a common source of subtle bugs. `===` compares exactly what is there.

**Industry standard:** ESLint `eqeqeq`, with its `"null": "ignore"` option for the `x == null` exception.

---

## FE-12 const, let, never var (Warn)

Declare with `const` by default, `let` only when the variable is reassigned, and never `var`.

Bad:
```ts
var temp = Date.parse(dt);
let secs = time / 1000;
```

Good:
```ts
const temp = Date.parse(dt);
const secs = time / 1000;
```

**Why it matters:** `var` is function-scoped and hoisted, which causes surprising bugs. `const` tells the reader a value will not change, and `let` flags the ones that do.

**Industry standard:** ESLint `no-var` and `prefer-const`.

---

## FE-13 Return types on public methods (Suggest)

Suggest an explicit return type on public methods of services and components, e.g. `validateString(str: string): boolean`, so callers see what comes back without reading the body. Not required where the type is obvious from a one-line body.

**Why it matters:** An explicit return type documents what a method promises, and TypeScript then catches any change in the body that would break its callers.

**Industry standard:** typescript-eslint `explicit-function-return-type` and `explicit-module-boundary-types`.

---

## FE-14 Braces on if, for and while (Warn)

The TypeScript twin of CS-04. When the body is a **single statement**, leave out the braces and put the statement on the next line, or on the same line if it is a short guard. When the body has more than one statement, keep the braces, **even if the statements all fit on one line**: without braces only the first statement is conditional.

**Exception for markup.** When the single statement is a block of JSX or HTML spanning several lines, such as `return (<div>...</div>);` with markup inside, keep the braces. Without them, the condition and its multi-line markup are hard to tell apart.

**Exception: a loop whose body is an `if` keeps its braces.** As in CS-04, when a `for`, `for...of`, `for...in`, `while` or `do` loop contains an `if` statement, the loop keeps its braces, even when the `if` is the only statement in it. Never flag these braces under FE-14. The `if` inside still follows the rule.

Good (do not flag):
```ts
for (const result of season.results) {
  if (result.finishers.length > 0)
    racesDone.add(result.raceNumber);
}
```

Bad:
```ts
if (maOverrides[s]?.mat != null && maOverrides[s].mat !== '') {
  return parseFloat(maOverrides[s].mat) / 100;
}
```

Good:
```ts
if (maOverrides[s]?.mat != null && maOverrides[s].mat !== '')
  return parseFloat(maOverrides[s].mat) / 100;
```

Must keep its braces (three statements, one line):
```ts
if (provider && !data.providers.includes(provider)) {
  setProvider(null); setService(null); setDetailId(null);
}
```

**Why it matters:** Leaving braces off single statements saves lines, while keeping them on multi-statement bodies avoids the bug where only the first statement is conditional.

**Industry standard:** ESLint `curly`, whose `multi-or-nest` option is closest to this rule.

---

## FE-15 Readable hooks (Warn)

A `useEffect` should be readable at a glance: what it reacts to, and what it does. Flag effects that run past roughly 15 lines, nest `try`/`catch` inside an inline async function, or mix several jobs. Move the logic into a named function or a custom hook, so the effect itself is a few lines.

Bad: a 30-line `useEffect` containing an inline `(async () => { ... })()` with fetching, parsing, error handling and loading state all mixed together.

Good:
```tsx
// #region Data loading
const { parsed, loading, error } = useWorkbook(workbook, workbookUrl, dataProp, cbs);
// #endregion
```

```ts
// Fetch the workbook bytes from a URL
async function fetchWorkbook(url: string): Promise<ArrayBuffer> {
  const res = await fetch(url, { cache: 'no-store' });
  if (!res.ok) throw new Error(`Could not fetch the spreadsheet (HTTP ${res.status}).`);
  return res.arrayBuffer();
}
```

with `useWorkbook` in its own file, holding the state and a short effect that calls `fetchWorkbook` and `parseWorkbook`.

**Why it matters:** Effects are where React bugs hide (stale values, missing clean-up, race conditions), so they need to be the easiest code in the file to read.

**Industry standard:** React documentation: "You Might Not Need an Effect" and "Reusing Logic with Custom Hooks"; ESLint `react-hooks/exhaustive-deps`.
