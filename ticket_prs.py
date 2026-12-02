"""The open PRs of Jira tickets.

A ticket's PRs are the ones that name it in their title or branch (with or
without the hyphen: PROJ-123 or PROJ123) or link to it in their
description. They come from the PRs that pr-review-digest, a sibling
project, has fetched and saved, so they are as fresh as its last fetch, and
there are none without it.
"""

import json
import re
from pathlib import Path

# A ticket key in a file name, PR title, or branch: PROJ-123 or PROJ123.
DOCUMENT_KEY = re.compile(r"(?<![A-Za-z0-9])([A-Za-z]{2,})-?(\d+)(?!\d)")
# A ticket key in a link to the ticket.
BROWSE_KEY = re.compile(r"/browse/([A-Za-z][A-Za-z0-9]+)-(\d+)")
# The open PRs that pr-review-digest has fetched and saved.
PR_CACHE_FILE = Path.home() / ".cache" / "pr-review-digest" / "prs.json"


def open_prs():
    """Return {ticket key: [(PR label, URL, title)]}. Empty when
    pr-review-digest has saved none. The file is read again only when it
    has changed."""
    try:
        changed = PR_CACHE_FILE.stat().st_mtime
        if changed != open_prs.read:
            found = {}
            for prs in json.loads(PR_CACHE_FILE.read_text())["prs"].values():
                for pr in prs:
                    named = DOCUMENT_KEY.findall(f"{pr['title']} {pr['headRefName']}")
                    named += BROWSE_KEY.findall(pr.get("body") or "")
                    entry = (f"{pr['repo']}#{pr['number']}", pr["url"], pr["title"])
                    for project, number in dict.fromkeys(named):
                        found.setdefault(f"{project.upper()}-{number}", []).append(entry)
            open_prs.found, open_prs.read = found, changed
    except (OSError, ValueError, KeyError, TypeError):
        return {}
    return open_prs.found


open_prs.found, open_prs.read = {}, None
