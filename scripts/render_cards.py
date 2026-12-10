#!/usr/bin/env python3
"""Render a self-contained contribution SVG. STATIC=1 disables entrance animation."""
import json, os, datetime, html
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
path=ROOT/"data"/"contributions.json"
if not path.exists():
    print("No contributions JSON yet; skipping graph")
    raise SystemExit(0)
days=json.loads(path.read_text()).get("days",[])
counts={}
for item in days:
    try: counts[datetime.date.fromisoformat(item["date"])]=max(0,int(item["count"]))
    except (KeyError,ValueError,TypeError): pass
today=datetime.date.today()
start=today-datetime.timedelta(days=364)
week0=start-datetime.timedelta(days=start.weekday())
total=sum(v for d,v in counts.items() if start<=d<=today)
active=sum(v>0 for d,v in counts.items() if start<=d<=today)
palette=["#18212d","#23434d","#277b83","#3fbbb7","#9cf4db"]
parts=['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="242" viewBox="0 0 900 242">','<rect width="900" height="242" rx="18" fill="#090c12"/>','<rect x="1" y="1" width="898" height="240" rx="17" stroke="#293342" fill="none"/>']
parts+=['<style><![CDATA[text{font-family:monospace}@keyframes appear{from{opacity:0}to{opacity:1}}.d{animation:appear .5s ease both}@media(prefers-reduced-motion:reduce){.d{animation:none}}]]></style>']
parts += ['<text x="26" y="40" fill="#71e5de" font-size="14" font-family="monospace">CONTRIBUTION SIGNAL</text>',f'<text x="870" y="40" fill="#f0f4fb" text-anchor="end" font-size="13" font-family="monospace">{total:,} contributions · {active} active days</text>']
for w in range(53):
 for r in range(7):
  day=week0+datetime.timedelta(days=7*w+r)
  if not start<=day<=today:continue
  n=counts.get(day,0)
  level=0 if not n else min(4,1+(n>=2)+(n>=5)+(n>=10))
  attrs='' if os.getenv("STATIC")=="1" else f' class="d" style="animation-delay:{min(1.6,w*.025):.2f}s"'
  parts.append(f'<rect x="{26+w*16}" y="{66+r*16}" width="12" height="12" rx="2" fill="{palette[level]}"{attrs}/>')
parts.append('<text x="26" y="215" fill="#a6b4c6" font-size="12" font-family="monospace">Last 365 days · public activity</text></svg>')
out=ROOT/"cards"/"contributions.svg";out.parent.mkdir(parents=True,exist_ok=True);out.write_text("".join(parts))
print("Updated",out)
