# Python rules

Applies to `.py` files. Run the rules in `general.md` as well.

Severity key: **Block** (absolutely must change), **Warn** (must change), **Suggest** (should change), **Pref** (could change). See "Severity levels" in `SKILL.md`.

## Contents

- PY-01 File header (Warn)
- PY-02 Import structure (Warn)
- PY-03 Global variables at the top (Warn)
- PY-04 Two blank lines between functions (Pref)
- PY-05 Entry point at the bottom (Block)
- PY-06 No dangerous calls (Block)
- PY-07 Exception handling (Warn)
- PY-08 f-strings, not concatenation (Warn)
- PY-09 Open files with an encoding (Suggest)
- PY-10 One naming style per file (Warn)
- PY-11 Code is real estate (Warn)

---

## PY-01 File header (Warn)

Every Python file starts with who wrote it, which version it is, and a brief description of what it does:

```python
### Author: Jane Smith, Sam Patel
### Version: v2
### Purpose: Trims stray spaces from every cell of the CSV files in a folder
```

Flag files with no header, or with any of the three lines missing. When a commit changes what a script does, check the Purpose line still describes it, and suggest bumping the Version.

---

## PY-02 Import structure (Warn)

The Python equivalent of FE-01 and CS-01. Imports sit under the header in two labelled groups, with one blank line between them:

1. `# External Modules`: the standard library and third-party packages (`csv`, `os`, `datetime`, `requests`, `progress`)
2. `# Internal Modules`: modules from within the project

Within each group, sort alphabetically by module name, case-insensitively, mixing `import x` and `from x import y` lines.

**Exception:** some packages must be imported in a particular order (e.g. `matplotlib.use(...)` before `import matplotlib.pyplot`, or a `sys.path` change before an internal import). Keep that order, and do not flag it, but ask for a short `#` comment saying why if there isn't one.

Bad:
```python
# External Modules
import csv
import time
from datetime import datetime
from progress.bar import Bar
import os
```

Good:
```python
# External Modules
import csv
from datetime import datetime
import os
from progress.bar import Bar
```

(`time` was never used, so GEN-07 removes it.)

---

## PY-03 Global variables at the top (Warn)

Variables used across the file are declared after the imports and before any functions, under a `# Global Variables` label. Flag module-level variables declared between or after functions.

Also flag a global list or dict that functions keep adding to, when it is never cleared between runs of the work (e.g. between files in a loop): it carries data from one run into the next. Usually it should be a local variable passed between functions instead.

```python
# Global Variables
CSV_EXTENSION = ".csv"
```

---

## PY-04 Two blank lines between functions (Pref)

Leave two blank lines between top-level functions and classes, and before the first one (counting from the end of the imports or globals). Comments and decorators belong to the function below them, so count the blank lines above those. One blank line between methods inside a class.

`scripts/check_lines.py` checks this automatically.

---

## PY-05 Entry point at the bottom (Block)

A script that is run directly (e.g. from cmd), rather than imported as part of a bigger project, ends with:

```python
def main():
    ...


if __name__ == "__main__":
    main()
```

- `main()` is defined directly above the `if __name__ == "__main__":` block.
- Every other function is defined above `main()`.
- No code runs at module level apart from imports, globals and this block.

Modules that are only ever imported (in a package, or used by another script) do not need the block. If it is unclear whether a file is run directly, look for `input()`, `argparse`, or a README or batch file that runs it.

---

## PY-06 No dangerous calls (Block)

Flag these unless the input is fully under the code's control, and explain the risk:

- `eval()` and `exec()` on anything built from input, files or network data
- `subprocess` or `os.system` with `shell=True` and any variable in the command
- `pickle.load` / `pickle.loads` on files or data from outside the program
- `yaml.load` without `Loader=yaml.SafeLoader` (use `yaml.safe_load`)
- `requests` calls with `verify=False`
- SQL built with string formatting or `+` instead of parameters

---

## PY-07 Exception handling (Warn)

The Python equivalent of CS-06 and CS-08:

- Catch specific exceptions (`FileNotFoundError`, `ValueError`) rather than bare `except:` or `except Exception` around a whole program.
- An `except` that does not re-raise should log or report the error with enough detail to act on, or have a `#` comment saying why it is safe to ignore.
- When raising a new exception from inside `except`, chain it: `raise ConversionError("...") from e`.
- Check inputs before using them, rather than relying on the exception: e.g. check a path exists and is a folder before listing it.

Bad:
```python
try:
    ...
except Exception as e:
    print(e)
```

Good:
```python
except FileNotFoundError:
    print(f"Error: could not find the folder {folder_path}")
```

---

## PY-08 f-strings, not concatenation (Warn)

The Python twin of FE-09 and CS-11. When text and variables are combined, use an f-string rather than `+`, `%` formatting, `.format()`, or several arguments to `print`.

Bad:
```python
print("converting" + file)
print('there are', count, 'files in the folder')
```

Good:
```python
print(f"Converting {file}")
print(f"There are {count} files in the folder")
```

---

## PY-09 Open files with an encoding (Suggest)

Pass `encoding="utf-8"` (or the encoding the file really uses) to `open()` for text files. Without it, Python uses the machine's default, which differs between Windows and Linux, so the same script can read a file differently on another machine.

```python
with open(file_path, "r", newline="", encoding="utf-8") as file:
```

---

## PY-10 One naming style per file (Warn)

Functions and variables can use either snake_case (`convert_timestamp`, Python's usual style) or camelCase (`convertTimestamp`), but a file uses one or the other throughout. Flag files that mix them, and suggest whichever style the file mostly uses. Constants in UPPER_CASE (`CSV_EXTENSION`) and classes in PascalCase (`TimestampConverter`) are fine in either style.

Bad:
```python
def convertTimestamp(epoch_ms):
    new_time = ...
    tempTime = ...
```

Good:
```python
def convertTimestamp(epochMs):
    newTime = ...
    tempTime = ...
```

---

## PY-11 Code is real estate (Warn)

The same rules as FE-02 and CS-02: lines up to **120 characters, not counting indentation**, condensing constructs spread over more lines than they need, and the same exceptions (130 for a single unbreakable item, long regular expressions in named constants, and long text or prompts). Python scripts are not currently analysed by SonarCloud, but neat code is still neat code. Like CS-02 and FE-02, these findings get `lines_now` and `lines_after` in `findings.json`.

