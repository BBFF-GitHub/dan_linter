#!/usr/bin/env python3
"""Make sure the repo's .gitignore keeps Dan Linter reports out of commits.

Usage:
  python ensure_gitignore.py <repo root>

Adds ".dan-linter/" to .gitignore (creating the file if there isn't one), unless it is already covered.
Prints what it did, so the report can mention it.
"""
import os
import sys

ENTRY = ".dan-linter/"


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 1
    path = os.path.join(sys.argv[1], ".gitignore")
    existing = open(path, encoding="utf-8").read() if os.path.exists(path) else None
    if existing is not None and any(line.strip().strip("/") == ".dan-linter" for line in existing.splitlines()):
        print(".gitignore already covers .dan-linter/")
        return 0
    with open(path, "a", encoding="utf-8") as handle:
        if existing and not existing.endswith("\n"):
            handle.write("\n")
        handle.write(f"\n# Dan Linter reports\n{ENTRY}\n" if existing else f"# Dan Linter reports\n{ENTRY}\n")
    print(f"{'Added .dan-linter/ to' if existing is not None else 'Created'} {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
