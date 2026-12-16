# PR comments

Every finding in the report has a **PR comment to add**: the comment a reviewer would leave on that line in Azure DevOps, ready to paste. These are Dan's own review comments, so use the wording below exactly, filling in the parts in square brackets. Put the result in the finding's `pr_comment` field.

Write the comment as it should appear in the PR: no Markdown, and no tier, rule ID or "Dan Linter says". Rule IDs never appear in PR comments. The report and `scripts/post_pr_comments.py` put the tier in front automatically, e.g. `[WARN] Using "var" here...`. Where a template below includes code, write the code exactly, because the comment is pasted as plain text.

## Crib sheet

| Rule | When | PR comment |
|---|---|---|
| CTRL-01 | Always | Do we need a [Route] tag for this controller to communicate with the front-end? |
| CTRL-02 | Always | Please add [MISSING PART] |
| CTRL-03 | Always | Can this be moved to an AppCode or Utilities class instead? Controllers should only contain public-facing methods |
| CTRL-05 | Always | Arguably, most of the logic here would be better placed in an AppCode or Utilities class, to keep the Controller light-weight |
| FE-01 | Always | Please tidy import statements up; break them up into [GROUPS], and make sure all groups are ordered alphabetically |
| CS-02, FE-02, PY-11 | Code can be condensed | Based on Dan Linter, can be condensed; [X] lines -> down to [Y] lines |
| CS-02, FE-02, PY-11 | A line is too long | Based on Dan Linter, we should break this line up[ at SPLIT POINT] |
| CS-03 | Comment parts missing | Please add [PARTS] |
| CS-03 | Property descriptions used instead | Please move the property descriptions into <param> comments |
| FE-13 | Method returns a value or object | Please define method return type |
| FE-13 | Method returns nothing | Please define method return type as void |
| CS-12 | Always | Using "var" here as the variable type is not best practice. Please be explicit with the type |
| GEN-04 | Always | Make variable a constant? |
| GEN-05 | A method is too big | Method is too big and doing too much! Please split |
| GEN-05 | A C# class is too big | Class is too big and doing too much! Please split |
| GEN-05 | A React, TypeScript or Angular class or component is too big | Function is too big and doing too much! Please split |
| GEN-05 | A nested ternary chain, or messy code | Messy! Please tidy |
| GEN-06 | A method parameter | Better parameter name needed here |
| GEN-06 | A variable | Better variable name needed here |
| GEN-08 | Always | Please merge conditions together |
| FE-03 | Always | Multiple lines of comment should be wrapped around /** ... */ |
| CS-04, FE-14 | Always | Only 1 action in the If statement action, so don't need braces |
| CS-11 | Always | Should be re-written as $"[REWRITTEN STRING]" |
| FE-09 | Always | Should be re-written as `[REWRITTEN STRING]` |
| GEN-14 | Always | Very AI-heavy comment structure. Please tidy |
| CSS-03 | Always | Please make sure CSS style elements are ordered alphabetically! |
| CSS-04 | Always | Please add a blank line between CSS style elements |
| CSS-05 | Always | Please move the styling into a CSS class, rather than hardcoding it on the element |
| CSS-07 | Always | Please create and use a shared colour variable, rather than hardcoded here |

## Filling in the blanks

- **CTRL-02 [MISSING PART]:** the attribute the report says is missing, e.g. `Please add ProducesResponseType(StatusCodes.Status400BadRequest)`. If several are missing, list them all, separated by commas.
- **FE-01 [GROUPS]:** name only the groups the file actually needs, in this order: "External Components" if it imports third-party packages, "Company UI Tailwind components" if it imports from `@company/ui`, and "Internal Components" if it imports files from the project. Join them naturally: "External Components and Internal Components", or "External Components, Company UI Tailwind components, and Internal Components".
- **CS-02 / FE-02 [X] and [Y]:** the same numbers as the finding's `lines_now` and `lines_after`.
- **CS-02 / FE-02 [ at SPLIT POINT]:** if the fix names a place to split the line, add it to the end, e.g. "Based on Dan Linter, we should break this line up after `.Where(...)`". Otherwise leave it off.
- **CS-03 [PARTS]:** only the parts that are missing, joined naturally: "summary comment", "param comments", "returns comment", e.g. "Please add summary comment and param comments".
- **GEN-06 plurals:** if one line has several badly named parameters or variables, make it plural: "Better parameter names needed here", "Better variable names needed here".
- **CS-11 / FE-09 [REWRITTEN STRING]:** the actual line, rewritten. For `"Hello there, " + name + "!"`, CS-11 gives `Should be re-written as $"Hello there, {name}!"`, and FE-09 gives ``Should be re-written as `Hello there, ${name}!` ``.

## Rules not on the crib sheet

Write a comment in the same voice: short, direct and friendly, as a reviewer would type it on the line. Use "Please..." for a clear fix, and a question for a judgement call. One sentence, two at most. For example:

- CS-01: "Please tidy using statements up; break them up into External Components and Internal Components, and make sure both groups are ordered alphabetically"
- CS-06: "Please pass the original exception in as the inner exception, so we don't lose the real error"
- GEN-02: "Please remove the commented-out code"
- GEN-15: "This looks the same as [OTHER PLACE]. Can it be moved into a shared Utilities method?"
- PY-01: "Please add the Author, Version and Purpose header to the top of the file"
- CSS-02: "Please use kebab-case for class names (e.g. risk-table)"
- SEC-01: "Please use parameters here, rather than building the SQL from strings"
- SEC-11: "Please check the current user is allowed to see this record before returning it"
- PERF-01: "This runs a query for every item in the loop. Can it be loaded in one go before the loop?"
- PERF-03: "Please await this, rather than blocking on .Result"
- PY-10: "Please use one naming style across the file (camelCase or snake_case)"
- PY-05: "Please add the if __name__ == "__main__": block at the bottom, with main() directly above it"

A finding under "Worth a second look" is already a question; its PR comment is that question.
