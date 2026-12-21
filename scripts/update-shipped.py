#!/usr/bin/env python3
"""Rewrites the 'Recently shipped' list in README.md from the latest merged pull requests of the featured repositories.

Needs the gh CLI with a token that can read public repositories (the workflow's GITHUB_TOKEN is enough).
"""
import json
import re
import subprocess
import sys

REPOS = ["Alex-Fix/morph", "Alex-Fix/drift"]
PER_REPO = 5
START, END = "<!-- shipped:start -->", "<!-- shipped:end -->"


def merged(repo: str) -> list[dict]:
    out = subprocess.run(
        ["gh", "pr", "list", "--repo", repo, "--state", "merged", "--limit", str(PER_REPO),
         "--json", "number,title,mergedAt,url"],
        check=True, capture_output=True, text=True).stdout
    return [{**pr, "repo": repo} for pr in json.loads(out)]


def clean(title: str) -> str:
    # Titles come from GitHub: keep them to one plain line and neutralise Markdown/HTML.
    t = re.sub(r"\s+", " ", title).strip()
    t = re.sub(r"\s*\(#\d+\)\s*$", "", t)
    return re.sub(r"([\\`*_\[\]<>|])", r"\\\1", t)[:110]


def main() -> int:
    prs = sorted((p for r in REPOS for p in merged(r)), key=lambda p: p["mergedAt"], reverse=True)[:8]
    lines = [f"- **{p['repo'].split('/')[1]}** · [{clean(p['title'])}]({p['url']}) · {p['mergedAt'][:10]}" for p in prs]
    block = START + "\n" + "\n".join(lines) + "\n" + END
    text = open("README.md", encoding="utf-8").read()
    new, n = re.subn(re.escape(START) + r".*?" + re.escape(END), lambda _: block, text, flags=re.S)
    if n != 1:
        print("markers not found exactly once", file=sys.stderr)
        return 1
    if new != text:
        open("README.md", "w", encoding="utf-8").write(new)
    return 0


if __name__ == "__main__":
    sys.exit(main())
