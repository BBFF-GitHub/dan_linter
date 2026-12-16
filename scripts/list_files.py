#!/usr/bin/env python3
"""List the files a Dan Linter audit should review, grouped by folder, with the ignore rules applied.

Usage:
  python list_files.py <repo root>                     review src, tests and docs (plus root .md files)
  python list_files.py <repo root> src/Api src/Web     review only the given folders
  python list_files.py <repo root> --json              same, as JSON for further processing
  python list_files.py <repo root> --no-docs           leave out docs and Markdown files

If the repo has none of src, tests or docs, the whole repo is listed (minus the ignore rules).
"""
import fnmatch
import json
import os
import sys

# Folders skipped wherever they appear: the first set from Dan's list, the rest build output and tooling
IGNORED_DIR_NAMES = {".azure", "Properties", ".git", ".vs", ".vscode", ".idea", "node_modules", "bin", "obj", "dist",
                     "build", "coverage", "__pycache__", ".venv", "venv"}
# Folder paths skipped, relative to the repo root
IGNORED_DIR_PATTERNS = ["src/*/public"]
IGNORED_FILE_PATTERNS = ["openapi.json", ".editorconfig", ".gitattributes", ".gitignore", "docker-compose.yml",
                         "package-lock.json", "package.json", "*.sln", "nuget.config", "*.csproj", ".dockerignore",
                         "Dockerfile", ".env.example", ".npmrc", "tsconfig.json", "*.d.ts", "msalConfig.ts", "msalInstance.ts",
                         "*.Designer.cs", "*.min.js", "*.min.css"]
FOCUS_FOLDERS = ["src", "tests", "test", "docs"]
KINDS = {".cs": "csharp", ".ts": "frontend", ".tsx": "frontend", ".js": "frontend", ".jsx": "frontend",
         ".html": "frontend", ".md": "docs", ".py": "python", ".css": "css", ".scss": "css"}


def ignored_dir(relative_dir):
    name = os.path.basename(relative_dir)
    path = relative_dir.replace(os.sep, "/")
    return name in IGNORED_DIR_NAMES or any(fnmatch.fnmatch(path, p) for p in IGNORED_DIR_PATTERNS)


def ignored_file(name):
    return any(fnmatch.fnmatch(name, p) for p in IGNORED_FILE_PATTERNS)


def folder_key(folder):
    """Folder hierarchy order: a folder comes before its subfolders, and names sort case-insensitively."""
    return tuple(part.lower() for part in folder.split("/") if part not in ("", "."))


def walk(root, start):
    for current, dirs, files in os.walk(os.path.join(root, start)):
        relative = os.path.relpath(current, root)
        dirs[:] = sorted((d for d in dirs if not ignored_dir(os.path.normpath(os.path.join(relative, d)))), key=str.lower)
        for name in sorted(files, key=str.lower):
            yield os.path.normpath(os.path.join(relative, name)).replace(os.sep, "/"), name


def main():
    args = [a for a in sys.argv[1:] if a not in ("--json", "--no-docs")]
    no_docs = "--no-docs" in sys.argv
    if not args:
        print(__doc__)
        return 1
    root, targets = args[0], args[1:]
    if not targets:
        targets = [f for f in FOCUS_FOLDERS if os.path.isdir(os.path.join(root, f)) and not (no_docs and f == "docs")]
        root_docs = [] if no_docs else [f for f in sorted(os.listdir(root)) if f.lower().endswith(".md")]
    else:
        root_docs = []
    whole_repo = not targets and not root_docs

    groups, skipped = {}, []
    files = [(f, f) for f in root_docs]
    for target in (["."] if whole_repo else targets):
        files.extend(walk(root, target))
    for path, name in files:
        kind = KINDS.get(os.path.splitext(name)[1].lower())
        if ignored_file(name) or (no_docs and kind == "docs"):
            continue
        if not kind:
            skipped.append(path)
            continue
        folder = os.path.dirname(path) or "."
        groups.setdefault(folder, []).append({"path": path, "kind": kind})

    result = {"root": os.path.abspath(root).replace(os.sep, "/"), "whole_repo": whole_repo,
              "scope": "whole repo" if whole_repo else ", ".join(targets + root_docs),
              "folders": groups, "skipped": skipped}
    if "--json" in sys.argv:
        print(json.dumps(result, indent=2))
        return 0

    counts = {}
    for entries in groups.values():
        for entry in entries:
            counts[entry["kind"]] = counts.get(entry["kind"], 0) + 1
    print(f"Repo: {result['root']}\nScope: {result['scope']}")
    print("Files to review: " + ", ".join(f"{n} {k}" for k, n in sorted(counts.items())) if counts else "No files")
    for folder, entries in sorted(groups.items(), key=lambda item: folder_key(item[0])):
        print(f"\n{'(repo root)' if folder == '.' else folder + '/'} ({len(entries)})")
        for entry in entries:
            print(f"  [{entry['kind']}] {entry['path']}")
    if skipped:
        print(f"\nNot reviewed (no rules for these file types): {len(skipped)}")
        for path in skipped[:30]:
            print(f"  {path}")
        if len(skipped) > 30:
            print(f"  ...and {len(skipped) - 30} more")
    return 0


if __name__ == "__main__":
    sys.exit(main())
