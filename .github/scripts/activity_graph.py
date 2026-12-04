"""Render the last 30 days of GitHub contributions as a self-contained SVG."""
import json
import os
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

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
    bg1, bg2, border, fg, title, grid, line, line2 = (
        ("#0f172a", "#111c33", "#25324a", "#94a3b8", "#f1f5f9", "#1e293b", "#60a5fa", "#a78bfa") if dark else
        ("#ffffff", "#f1f5f9", "#d5dde8", "#64748b", "#0f172a", "#e2e8f0", "#2563eb", "#7c3aed"))
    bg, fill = bg1, line
    w, h, l, r, t, b = 850, 280, 48, 24, 48, 40
    pw, ph = w - l - r, h - t - b
    peak = max(1, max(c for _, c in points))
    top = max(4, -(-peak // 4) * 4)
    xs = [l + pw * i / (len(points) - 1) for i in range(len(points))]
    ys = [t + ph * (1 - c / top) for _, c in points]
    path = " ".join(f"{'M' if i == 0 else 'L'}{x:.1f},{y:.1f}" for i, (x, y) in enumerate(zip(xs, ys)))
    area = f"{path} L{xs[-1]:.1f},{t + ph} L{xs[0]:.1f},{t + ph} Z"
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
         f'font-family="Segoe UI,Helvetica,Arial,sans-serif">',
         f'<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{bg1}"/>'
         f'<stop offset="1" stop-color="{bg2}"/></linearGradient>'
         f'<linearGradient id="ac" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{line}"/>'
         f'<stop offset="1" stop-color="{line2}"/></linearGradient>'
         f'<linearGradient id="fl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{line}" stop-opacity=".28"/>'
         f'<stop offset="1" stop-color="{line}" stop-opacity="0"/></linearGradient></defs>',
         f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" fill="url(#bg)" stroke="{border}"/>',
         f'<rect x="14" y=".5" width="{w - 28}" height="2" rx="1" fill="url(#ac)" opacity=".9"/>',
         f'<text x="{l}" y="30" fill="{title}" font-size="16" font-weight="600" letter-spacing=".3">'
         f'Contribution Activity</text>',
         f'<text x="{w - r}" y="30" fill="{fg}" font-size="12" text-anchor="end">'
         f'Last {DAYS} days · {sum(c for _, c in points)} contributions</text>']
    for i in range(5):
        y = t + ph * i / 4
        s.append(f'<line x1="{l}" x2="{w - r}" y1="{y:.1f}" y2="{y:.1f}" stroke="{grid}"/>')
        s.append(f'<text x="{l - 8}" y="{y + 4:.1f}" fill="{fg}" font-size="11" text-anchor="end">'
                 f'{int(top * (1 - i / 4))}</text>')
    for i in range(0, len(points), 5):
        s.append(f'<text x="{xs[i]:.1f}" y="{h - 14}" fill="{fg}" font-size="11" text-anchor="middle">'
                 f'{points[i][0].strftime("%b %d")}</text>')
    s.append(f'<path d="{area}" fill="url(#fl)"/>')
    s.append(f'<path d="{path}" fill="none" stroke="url(#ac)" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>')
    for x, y, (_, c) in zip(xs, ys, points):
        if c:
            s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{bg1}" stroke="{line}" stroke-width="1.6"/>')
    s.append("</svg>")
    return "\n".join(s)


if __name__ == "__main__":
    pts = fetch()
    os.makedirs(OUT, exist_ok=True)
    for name, dark in (("activity-graph.svg", False), ("activity-graph-dark.svg", True)):
        with open(os.path.join(OUT, name), "w") as f:
            f.write(render(pts, dark))
