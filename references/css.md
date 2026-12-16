# CSS rules (CSS, SCSS and inline styles)

Applies to `.css` and `.scss` files. CSS-05 also applies to markup wherever it lives: `.html`, Angular templates, and `.tsx` / `.jsx` components. Run the rules in `general.md` as well, e.g. GEN-12 (alignment padding) and GEN-14 (decorative comments).

Severity key: **Block** (absolutely must change), **Warn** (must change), **Suggest** (should change), **Pref** (could change). See "Severity levels" in `SKILL.md`.

## Contents

- CSS-01 Imports at the top (Block)
- CSS-02 One naming case: kebab-case (Warn)
- CSS-03 Alphabetical order, with no reliance on order (Warn)
- CSS-04 Blank line between entries (Pref)
- CSS-05 No hardcoded inline styles (Warn; Suggest when the colour comes from the shared palette)
- CSS-06 Reduce style duplication (Warn)
- CSS-07 Colours from shared variables (Warn)
- CSS-08 `::ng-deep` at the bottom (Suggest)
- CSS-09 Meaningful class names (Warn)
- CSS-10 Nested styling is indented (Suggest)
- CSS-11 `@media` blocks between the main styling and `::ng-deep` (Suggest)

## File layout

CSS-01, CSS-03, CSS-08 and CSS-11 together give every stylesheet the same shape, top to bottom:

1. imports (`@import`, `@use`, `@forward`)
2. the main class and ID entries, in alphabetical order
3. `@media` blocks
4. `::ng-deep` entries

---

## CSS-01 Imports at the top (Block)

`@import`, `@use` and `@forward` go at the very top of the file, before any other entry (only `@charset` may come first). In plain CSS, an `@import` after other rules is ignored by the browser, so those styles silently never load; in SCSS, `@use` after other rules will not compile.

**Why it matters:** An `@import` after other rules is silently ignored by browsers, so those styles never load, and `@use` in the wrong place stops SCSS compiling.

**Industry standard:** The CSS specification (`@import` must come before all other rules except `@charset` and `@layer`); the Sass documentation for `@use`.

---

## CSS-02 One naming case: kebab-case (Warn)

Class and ID names are lower case words joined by hyphens: `risk-table`, `side-panel-header`. Flag `RiskTable`, `riskTable` and `risk_table`, and SCSS `&__element` / `&_modifier` suffixes that produce underscores. This covers names defined in stylesheets and custom class names used in markup. Tailwind's own utility classes (`flex`, `px-2`, `hover:bg-brand-wash`) are not affected.

`scripts/check_lines.py` checks selector names in `.css` and `.scss` files automatically.

**Why it matters:** One naming case means nobody has to guess how a class is spelt, and it matches how CSS properties and HTML attributes are written.

**Industry standard:** stylelint `selector-class-pattern`, which stylelint-config-standard sets to kebab-case.

---

## CSS-03 Alphabetical order, with no reliance on order (Warn)

Class and ID entries are in alphabetical order by selector, so any entry can be found at a glance.

Styling must work whatever order the entries are in. If two entries of equal specificity style the same element and the result depends on which comes last, that is a finding in itself: merge them, or make the one that should win more specific, so that sorting them is safe. Never just re-sort entries that override each other, because that can silently change how the page looks; fix the dependency first, then sort.

Bad:
```css
.table-row {
  color: #262626;
}

.header {
  font-weight: bold;
}
```

Good:
```css
.header {
  font-weight: bold;
}

.table-row {
  color: var(--text-primary);
}
```

**Why it matters:** Alphabetical order makes any entry quick to find, and styling that does not depend on order cannot break when entries are moved or added.

**Industry standard:** Team convention.

---

## CSS-04 Blank line between entries (Pref)

Leave one blank line between each class or ID entry.

`scripts/check_lines.py` checks this automatically.

**Why it matters:** Blank lines between entries make a long stylesheet easy to scan.

**Industry standard:** stylelint `rule-empty-line-before`, part of stylelint-config-standard.

---

## CSS-05 No hardcoded inline styles (Warn)

Do not set fixed styles on elements in markup. A style whose value is worked out at runtime is fine, because a stylesheet cannot do that.

Performance hints such as `willChange` / `will-change` and `contain` are not flagged: they tell the browser how to render, rather than styling the element.

**When the colour comes from the shared palette, it is a Suggest, not a Warn.** If an inline style's colour is a shared palette constant rather than a hardcoded value, e.g. `style={{ background: BRAND_SEETHROUGH_RED }}`, `style={{ color: BRAND_GREEN }}` or a border such as `` `2px solid ${BRAND_RED}` ``, the colour is already shared, so it is not hardcoded. It is still better as a theme class (`bg-brand-seethrough-red`, `text-brand-green`), so report it as a **Suggest**. Everything else stays a **Warn**: literal colours (`'#888'`) and other fixed values (`fontWeight: 400`, `width: 16`). When one style mixes both, report the Warn.

Bad:
```html
<div style="color: red; margin-top: 8px">
<span style={{ fontWeight: 'bold' }}>
<td [style.width]="'120px'">
```

Good (a class, or a dynamic value):
```html
<div class="error-message">
<span className="font-bold">
<div style={{ width: `${progress}%` }}>
<td [style.width.px]="columnWidth">
```

**Why it matters:** Inline styles cannot be reused, themed or changed in one place, and a strict Content Security Policy blocks them unless `unsafe-inline` is allowed.

**Industry standard:** Separation of concerns (structure in markup, presentation in stylesheets); Content Security Policy `style-src` guidance.

---

## CSS-06 Reduce style duplication (Warn)

Flag the same set of declarations repeated across selectors or files. Combine them into one selector list, a shared class, or an SCSS mixin or placeholder, so each style is written once.

Bad:
```css
.add-button {
  border-radius: 4px;
  padding: 6px 12px;
  font-weight: bold;
}

.edit-button {
  border-radius: 4px;
  padding: 6px 12px;
  font-weight: bold;
}
```

Good:
```css
.add-button,
.edit-button {
  border-radius: 4px;
  font-weight: bold;
  padding: 6px 12px;
}
```

**Why it matters:** A style written once means a design change is made once, and stylesheets stay small.

**Industry standard:** The DRY principle; Sass mixins and placeholder selectors exist for exactly this.

---

## CSS-07 Colours from shared variables (Warn)

Every colour comes from one shared palette, defined once. Flag **every** hardcoded colour (hex, `rgb()`, `rgba()`, `hsl()` or a named colour such as `red`) outside the palette, whether it appears once or many times, including:

- colours in stylesheets (`color: #333`)
- colours in inline styles and JavaScript (`style={{ color: '#888' }}`, `fill="#B0B0B0"`, chart themes)
- **Tailwind arbitrary colour values** (`bg-[#1A1A2E]`, `text-[#888]`). These are hardcoded colours disguised as classes, and are never the fix.

`scripts/check_lines.py` lists every hardcoded colour it finds, so none are missed. Lines that define the palette itself (a CSS custom property such as `--brand-red: #C0392B`, an SCSS variable, the Tailwind config) are not flagged, and nor are test files, where a colour is often the expected result being checked.

**How the palette should be shared.** One source of truth, used by every kind of file:

1. **The palette file** (e.g. `brandColours.js`) holds the colour values, with clear names (`BRAND_RED`, `BRAND_NAVY`).
2. **The Tailwind config** imports it into `theme.extend.colors`, so every colour becomes a class: `bg-brand-navy`, `border-brand-red`, `text-brand-grey`.
3. **Stylesheets** use Tailwind's `theme()` function, which reads the same config: `background: theme('colors.brand-red');`. A CSS file cannot import a JavaScript file, but this gets it the same value. (Alternatively, define CSS custom properties in `:root` and point the palette file and Tailwind config at `var(--brand-red)`.)
4. **Markup** uses the theme classes. **JavaScript that needs raw values** (chart libraries, SVG built in code) imports the palette file.

**Fixes must name colours that exist.** Before suggesting a class or variable, check the Tailwind config, the palette file and, if the project uses it, `@company/ui`, for a matching colour, and use its real name (e.g. if `brand-orange` is already in the theme, `border-brand-red` probably is too). If there is no match, say so and give the full fix: add `brand-navy: BRAND_NAVY` to the theme, then use `bg-brand-navy`. Never invent a class name like "a brand-red border class".

Bad:
```jsx
<header className="bg-[#1A1A2E]">
<text fill="#B0B0B0">
```

Good:
```jsx
<header className="bg-brand-navy">
<text className="fill-brand-grey">
```

**Why it matters:** One shared palette keeps colours on brand, makes themes such as dark mode possible, and lets a colour change be made in one place.

**Industry standard:** The design tokens approach (W3C Design Tokens Community Group); stylelint `color-no-hex` and `color-named` can enforce it.

---

## CSS-08 `::ng-deep` at the bottom (Suggest)

Every `::ng-deep` entry goes at the bottom of the file, after the main entries and the `@media` blocks, so the styles that reach into child components are all in one place. (`::ng-deep` is also deprecated in Angular, so GEN-10 may suggest an alternative, but that is a separate finding.)

**Why it matters:** Keeping `::ng-deep` at the bottom puts every style that reaches into child components in one place, so they are easy to review and to replace later.

**Industry standard:** Team convention. Angular marks `::ng-deep` as deprecated, so these entries are the first that will need replacing.

---

## CSS-09 Meaningful class names (Warn)

A class or ID name says what the element is or does, not what it looks like or when it was added. Flag names like `.box2`, `.temp`, `.new-style`, `.red-text` or `.left-thing`. `.risk-table-header` or `.error-message` say what they are for, and still make sense when the colour or position changes. GEN-06 applies the same idea to code.

**Why it matters:** A name that says what an element is still makes sense when the design changes; `.red-text` becomes wrong the day it turns blue.

**Industry standard:** W3C's long-standing advice to "use class with semantics in mind".

---

## CSS-10 Nested styling is indented (Suggest)

In SCSS, a selector nested inside another (e.g. a `b { }` inside `.card { }`) is indented one level further than its parent, as are its declarations.

Bad:
```scss
.card {
padding: 8px;
b {
font-weight: bold;
}
}
```

Good:
```scss
.card {
  padding: 8px;

  b {
    font-weight: bold;
  }
}
```

**Why it matters:** Indented nesting shows the hierarchy at a glance, the same as nested code blocks.

**Industry standard:** The Sass documentation's layout; formatters such as Prettier indent nesting this way.

---

## CSS-11 `@media` blocks between the main styling and `::ng-deep` (Suggest)

`@media` blocks go after all the main class and ID entries, and before any `::ng-deep` entries (see "File layout" above).

**Why it matters:** A fixed file layout means everyone knows where to find the responsive overrides.

**Industry standard:** Team convention.
