#!/usr/bin/env python3
"""Refresh the "activity" section of the profile README.

Lists my most recently updated public repositories between the
<!-- ACTIVITY:START --> and <!-- ACTIVITY:END --> markers in README.md.
Uses only the Python standard library. Run by .github/workflows/update-readme.yml.

Local test without the network:
    python scripts/update_readme.py --from-file sample_repos.json
"""
import datetime as dt
import json
import os
import re
import sys
import urllib.request

USER = os.environ.get("GH_USER", "tjoliveros25")
README = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "README.md")
START, END = "<!-- ACTIVITY:START -->", "<!-- ACTIVITY:END -->"
LIMIT = 6
SKIP = {USER.lower()}  # the profile repo itself


def fetch_repos():
    url = f"https://api.github.com/users/{USER}/repos?sort=pushed&per_page=30&type=owner"
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{USER}-profile-readme",
        "X-GitHub-Api-Version": "2022-11-28",
    })
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def clean(text):
    # Keep README markdown safe: no pipes, brackets or HTML from repo descriptions.
    text = re.sub(r"[<>\[\]|`*_]", "", text or "").strip()
    return (text[:117] + "…") if len(text) > 120 else text


def build(repos):
    rows = []
    for r in repos:
        if r.get("fork") or r.get("archived") or r.get("private") or r["name"].lower() in SKIP:
            continue
        pushed = dt.datetime.strptime(r["pushed_at"], "%Y-%m-%dT%H:%M:%SZ")
        desc = clean(r.get("description"))
        line = f"- **[{r['name']}]({r['html_url']})**"
        if desc:
            line += f": {desc}"
        line += f" · _updated {pushed:%b} {pushed.day}, {pushed:%Y}_"
        rows.append(line)
        if len(rows) >= LIMIT:
            break
    return "\n".join(rows) if rows else "- _No public activity yet._"


def main():
    if "--from-file" in sys.argv:
        with open(sys.argv[sys.argv.index("--from-file") + 1], encoding="utf-8") as f:
            repos = json.load(f)
    else:
        repos = fetch_repos()

    with open(README, encoding="utf-8") as f:
        readme = f.read()
    if START not in readme or END not in readme:
        sys.exit("Activity markers not found in README.md")

    body = build(repos)
    block = f"{START}\n{body}\n\n<sub>Updated automatically by a GitHub Action.</sub>\n{END}"
    updated = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _: block, readme, flags=re.S)

    if updated == readme:
        print("No changes.")
        return
    with open(README, "w", encoding="utf-8") as f:
        f.write(updated)
    print("README activity updated:\n" + body)


if __name__ == "__main__":
    main()
