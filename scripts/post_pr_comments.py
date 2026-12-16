#!/usr/bin/env python3
"""Post Dan Linter PR comments onto the matching lines of an Azure DevOps pull request.

Usage (from inside the repo):
  python post_pr_comments.py findings.json            dry run: show what would be posted, post nothing
  python post_pr_comments.py findings.json --post     post the comments
  python post_pr_comments.py findings.json --pr 1234  use this pull request instead of finding it from the branch

Options:
  --force   post even if the local code may not match the pull request (line numbers could be wrong)

Only Block, Warn and Suggest findings are posted, each tagged with its tier, e.g. "[WARN] ...".
Pref findings stay in the report. Comments already on the pull request are not posted again.

Sign-in uses a personal access token (PAT) with "Code (Read & write)" scope, read from the AZURE_DEVOPS_PAT
environment variable. The developer creates and sets it themselves; it is never passed on the command line.
"""
import base64
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

# Global Variables
API_VERSION = "7.1"
POSTED_TIERS = ("block", "warn", "suggest")
BASE_URL = os.environ.get("AZURE_DEVOPS_BASE_URL", "https://dev.azure.com")
REMOTE_PATTERNS = [
    re.compile(r"dev\.azure\.com/(?P<org>[^/]+)/(?P<project>[^/]+)/_git/(?P<repo>[^/]+?)(?:\.git)?/?$"),
    re.compile(r"ssh\.dev\.azure\.com:v3/(?P<org>[^/]+)/(?P<project>[^/]+)/(?P<repo>[^/]+?)(?:\.git)?/?$"),
    re.compile(r"(?P<org>[^/.@]+)\.visualstudio\.com/(?:DefaultCollection/)?(?P<project>[^/]+)/_git/(?P<repo>[^/]+?)/?$"),
]


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout.strip()


def tier_comment(finding):
    """The PR comment as posted: tier first, so the developer knows how important it is."""
    return f"[{finding['severity'].upper()}] {finding['pr_comment']}"


def line_range(lines):
    numbers = [int(n) for n in re.findall(r"\d+", str(lines))]
    if not numbers:
        return None
    return numbers[0], (numbers[1] if "-" in str(lines) and len(numbers) > 1 else numbers[0])


def parse_remote(url):
    for pattern in REMOTE_PATTERNS:
        match = pattern.search(url)
        if match:
            return {key: urllib.parse.unquote(value) for key, value in match.groupdict().items()}
    return None


class AzureDevOps:
    def __init__(self, org, project, repo, token):
        self.root = (f"{BASE_URL}/{urllib.parse.quote(org)}/{urllib.parse.quote(project)}/_apis/git/repositories/"
                     f"{urllib.parse.quote(repo)}")
        self.auth = "Basic " + base64.b64encode(f":{token}".encode()).decode()

    def call(self, path, body=None):
        separator = "&" if "?" in path else "?"
        request = urllib.request.Request(f"{self.root}{path}{separator}api-version={API_VERSION}",
                                         data=json.dumps(body).encode() if body is not None else None,
                                         method="POST" if body is not None else "GET",
                                         headers={"Authorization": self.auth, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.loads(response.read() or b"{}")
        except urllib.error.HTTPError as error:
            if error.code in (401, 403):
                raise SystemExit("Azure DevOps refused the sign-in. Check AZURE_DEVOPS_PAT is set, has not "
                                 "expired, and has Code (Read & write) scope.") from error
            if error.code == 404:
                raise SystemExit("Azure DevOps could not find the repo or pull request. Check the git remote "
                                 "and the pull request number.") from error
            raise SystemExit(f"Azure DevOps returned an error ({error.code}): {error.read()[:300]!r}") from error
        except urllib.error.URLError as error:
            raise SystemExit(f"Could not reach Azure DevOps ({error.reason}). Check the network connection.") from error

    def active_pr_for(self, branch):
        query = urllib.parse.urlencode({"searchCriteria.sourceRefName": f"refs/heads/{branch}",
                                        "searchCriteria.status": "active"})
        found = self.call(f"/pullrequests?{query}").get("value", [])
        return found[0] if found else None

    def existing_comments(self, pr_id):
        existing = set()
        for thread in self.call(f"/pullRequests/{pr_id}/threads").get("value", []):
            context = thread.get("threadContext") or {}
            start = (context.get("rightFileStart") or {}).get("line")
            for comment in thread.get("comments", []):
                existing.add((context.get("filePath"), start, (comment.get("content") or "").strip()))
        return existing

    def post(self, pr_id, path, start, end, text):
        self.call(f"/pullRequests/{pr_id}/threads", {
            "comments": [{"parentCommentId": 0, "content": text, "commentType": 1}],
            "status": "active",
            "threadContext": {"filePath": path, "rightFileStart": {"line": start, "offset": 1},
                              "rightFileEnd": {"line": end, "offset": 1}}})


def main():
    args = sys.argv[1:]
    if not args or args[0].startswith("--"):
        print(__doc__)
        return 1
    with open(args[0], encoding="utf-8") as handle:
        findings = json.load(handle).get("findings", [])
    posting, force = "--post" in args, "--force" in args
    pr_id = args[args.index("--pr") + 1] if "--pr" in args else None

    token = os.environ.get("AZURE_DEVOPS_PAT")
    if not token:
        print("AZURE_DEVOPS_PAT is not set. Create a personal access token in Azure DevOps (User settings > "
              "Personal access tokens) with Code (Read & write) scope, and set it as the AZURE_DEVOPS_PAT "
              "environment variable. Do not paste the token into the chat.")
        return 1
    remote = parse_remote(git("remote", "get-url", "origin"))
    if not remote:
        print("The git remote 'origin' is not an Azure DevOps repo, so there is no pull request to comment on.")
        return 1

    devops = AzureDevOps(remote["org"], remote["project"], remote["repo"], token)
    branch = git("rev-parse", "--abbrev-ref", "HEAD")
    pr = devops.call(f"/pullRequests/{pr_id}") if pr_id else devops.active_pr_for(branch)
    if not pr:
        print(f"No open pull request for branch '{branch}' yet. Raise the pull request, then run this again "
              f"with the same findings file.")
        return 1
    pr_id = pr["pullRequestId"]

    # Line numbers are only right if the code that was linted is the code in the pull request
    pr_commit = (pr.get("lastMergeSourceCommit") or {}).get("commitId", "")
    to_post = [f for f in findings if f.get("severity") in POSTED_TIERS and f.get("pr_comment") and line_range(f["lines"])]
    changed = [f for f in {x["file"] for x in to_post} if git("status", "--porcelain", "--", f)]
    problems = []
    if pr_commit and pr_commit != git("rev-parse", "HEAD"):
        problems.append(f"the pull request's latest commit ({pr_commit[:8]}) is not the commit checked out here")
    if changed:
        problems.append(f"{len(changed)} file(s) with findings have uncommitted changes: {', '.join(sorted(changed))}")
    if problems and not force:
        print("Line numbers may not match the pull request, because " + "; and ".join(problems) + ". Commit and "
              "push, check out the pull request's branch, re-run the Dan Linter, then post. (--force skips this.)")
        return 1

    existing = devops.existing_comments(pr_id)
    planned, skipped = [], 0
    for finding in to_post:
        start, end = line_range(finding["lines"])
        path = "/" + finding["file"].replace("\\", "/").lstrip("/")
        text = tier_comment(finding)
        if (path, start, text) in existing:
            skipped += 1
            continue
        planned.append((path, start, end, text))

    counts = {tier: sum(1 for f in to_post if f["severity"] == tier) for tier in POSTED_TIERS}
    print(f"Pull request {pr_id}: {pr.get('title', '')}")
    print(f"{len(planned)} comment(s) to post ({counts['block']} Block, {counts['warn']} Warn, "
          f"{counts['suggest']} Suggest in the findings), {skipped} already on the pull request")
    for path, start, end, text in planned:
        print(f"  {path}:{start}{f'-{end}' if end != start else ''}  {text}")
    if not posting:
        print("Dry run: nothing posted. Run again with --post to post these comments.")
        return 0
    for path, start, end, text in planned:
        devops.post(pr_id, path, start, end, text)
    print(f"Posted {len(planned)} comment(s) to pull request {pr_id}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
