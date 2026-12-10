#!/usr/bin/env python3
"""Collect public daily contribution counts without an API token."""
import json, re, datetime, urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
class Parser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}
    def handle_starttag(self, tag, attrs):
        if tag not in ("td", "rect"): return
        a = dict(attrs)
        day = a.get("data-date") or a.get("data-day")
        count = a.get("data-count")
        if day and count is not None and re.fullmatch(r"\\d{4}-\\d{2}-\\d{2}", day):
            try: self.days[day] = int(count)
            except ValueError: pass

url = "https://github.com/users/CR-8/contributions"
req = urllib.request.Request(url, headers={"User-Agent": "cr8-profile-renderer/1.0"})
with urllib.request.urlopen(req, timeout=25) as response:
    page = response.read().decode("utf-8")
parser = Parser()
parser.feed(page)
if len(parser.days) < 100:
    raise RuntimeError("Contribution layout changed; refusing to overwrite data")
output = ROOT / "data" / "contributions.json"
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(json.dumps({"source":url,"fetched_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"days":[{"date":d,"count":n} for d,n in sorted(parser.days.items())]},indent=2)+"\\n")
print("Found",len(parser.days),"contribution dates")
