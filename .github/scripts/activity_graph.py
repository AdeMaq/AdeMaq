"""Render the last 30 days of GitHub contributions as a self-contained SVG."""
import json
import os
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

from hud import THEMES, frame, glow_attr

USER = os.environ.get("GH_USER", "AdeMaq")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT = sys.argv[1] if len(sys.argv) > 1 else "dist"
DAYS = 30

QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar {
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def fetch():
    now = datetime.now(timezone.utc)
    start = now - timedelta(days=DAYS + 1)
    body = json.dumps({"query": QUERY, "variables": {
        "login": USER, "from": start.isoformat(), "to": now.isoformat()}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql", data=body,
        headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        data = json.load(r)
    weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = {d["date"]: d["contributionCount"] for w in weeks for d in w["contributionDays"]}
    today = now.date()
    return [(today - timedelta(days=i), days.get(str(today - timedelta(days=i)), 0))
            for i in range(DAYS - 1, -1, -1)]


def render(points, dark):
    t = THEMES[dark]
    w, h, l, r, top_m, bot_m = 850, 300, 58, 30, 74, 46
    pw, ph = w - l - r, h - top_m - bot_m
    peak = max(1, max(c for _, c in points))
    top = max(4, -(-peak // 4) * 4)
    xs = [l + pw * i / (len(points) - 1) for i in range(len(points))]
    ys = [top_m + ph * (1 - c / top) for _, c in points]
    path = " ".join(f"{'M' if i == 0 else 'L'}{x:.1f},{y:.1f}" for i, (x, y) in enumerate(zip(xs, ys)))
    area = f"{path} L{xs[-1]:.1f},{top_m + ph} L{xs[0]:.1f},{top_m + ph} Z"
    gl = glow_attr(t, "g")
    body = (f'<defs><linearGradient id="fl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["accent"]}" '
            f'stop-opacity=".30"/><stop offset="1" stop-color="{t["accent"]}" stop-opacity="0"/></linearGradient></defs>')
    for i in range(5):
        y = top_m + ph * i / 4
        body += (f'<line x1="{l}" x2="{w - r}" y1="{y:.1f}" y2="{y:.1f}" stroke="{t["edge"]}" stroke-opacity=".22" '
                 f'stroke-dasharray="3 5"/><text x="{l - 10}" y="{y + 3.5:.1f}" fill="{t["muted"]}" font-size="10" '
                 f'text-anchor="end">{int(top * (1 - i / 4))}</text>')
    for i in range(0, len(points), 5):
        body += (f'<text x="{xs[i]:.1f}" y="{h - 18}" fill="{t["muted"]}" font-size="10" text-anchor="middle">'
                 f'{points[i][0].strftime("%b %d").upper()}</text>')
    body += f'<g class="a"><path d="{area}" fill="url(#fl)"/>'
    body += (f'<path d="{path}" fill="none" stroke="url(#acg)" stroke-width="2.2" stroke-linejoin="miter"{gl}/>')
    for x, y, (_, c) in zip(xs, ys, points):
        if c:
            body += (f'<rect x="{x - 3:.1f}" y="{y - 3:.1f}" width="6" height="6" fill="{t["bg1"]}" '
                     f'stroke="{t["accent"]}" stroke-width="1.5"/>')
    body += '</g>'
    total = sum(c for _, c in points)
    return frame(w, h, t, "g", body, "SYS//ACTIVITY", "pulse", status=f"LAST {DAYS} DAYS / {total} CONTRIBUTIONS")


if __name__ == "__main__":
    pts = fetch()
    os.makedirs(OUT, exist_ok=True)
    for name, dark in (("activity-graph.svg", False), ("activity-graph-dark.svg", True)):
        with open(os.path.join(OUT, name), "w") as f:
            f.write(render(pts, dark))
