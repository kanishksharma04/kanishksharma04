#!/usr/bin/env python3
"""Save the public contribution calendar to data/contributions.json.

Reads the same HTML the profile page uses. No token and no packages needed.
If GitHub changes that page, this stops with an error and the last good
picture stays in place.
"""
import json
import os
import re
import sys
import time
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

USER = os.environ.get("PROFILE_USER", "kanishksharma04")
OUT = Path(__file__).resolve().parent.parent / "data" / "contributions.json"


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cells = {}  # cell id -> (date, level)
        self.tips = {}   # cell id -> tooltip text
        self._tip = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "td" and "ContributionCalendar-day" in (a.get("class") or "").split() and a.get("data-date"):
            self.cells[a["id"]] = (a["data-date"], int(a["data-level"]))
        elif tag == "tool-tip":
            self._tip = a.get("for")
            self.tips[self._tip] = ""

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self._tip = None

    def handle_data(self, text):
        if self._tip:
            self.tips[self._tip] += text


def parse(html):
    cal = Calendar()
    cal.feed(html)
    days = []
    for cell_id, (date, level) in cal.cells.items():
        m = re.match(r"\s*(No|[\d,]+) contribution", cal.tips.get(cell_id, ""))
        if not m:
            raise ValueError(f"no readable count for {date}")
        count = 0 if m[1] == "No" else int(m[1].replace(",", ""))
        days.append({"date": date, "count": count, "level": level})
    if len(days) < 350:
        raise ValueError(f"expected about 365 days, found {len(days)}")
    return sorted(days, key=lambda d: d["date"])


def download():
    req = urllib.request.Request(
        f"https://github.com/users/{USER}/contributions",
        headers={"User-Agent": "profile-readme"},
    )
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8")
        except OSError as e:
            if attempt == 2:
                raise
            print(f"retrying after: {e}", file=sys.stderr)
            time.sleep(5 * (attempt + 1))


if __name__ == "__main__":
    try:
        days = parse(download())
    except (OSError, ValueError) as e:
        sys.exit(f"Could not read the contribution calendar: {e}")
    OUT.write_text(json.dumps({"user": USER, "days": days}, separators=(",", ":")) + "\n")
    print(f"{sum(d['count'] for d in days)} contributions over {len(days)} days")
