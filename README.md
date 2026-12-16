# Dan Linter

*Dan Code is Neat Code, and Happy Dan means Happy Life (even if he's no longer here)!*

A Claude skill that checks code against the practices Dan Bennett looks for in code reviews. It covers C#/.NET,
Angular, TypeScript, React, Tailwind, CSS / SCSS, Python and Markdown, including security and performance. Findings
are graded Block, Warn, Suggest or Pref, and every run exports a PDF report.

## Use it

1. Zip this folder, with the folder itself at the top of the zip, and rename it to `dan-linter.skill`.
2. Upload it in Claude under Customize > Skills.
3. Say "run the Dan Linter", "Dan, check this" or "Dan, audit this repo".

## Where things are

- `SKILL.md`: what Claude follows on every run, with the rule index
- `references/`: the 99 rules, by language, plus security and performance, and the PR comment crib sheet
- `scripts/`: line checks, file listing, the report builder, Azure DevOps PR comment posting and a `.gitignore` helper
- `examples/`: files that pass every rule
- `assets/`: the "Does Dan approve?" photos

To change or add rules, read [HANDOVER.md](HANDOVER.md).
